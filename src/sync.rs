//! Optional git-based progress sync.
//!
//! `main` stays clean (exercise stubs only, used by everyone cloning the repo).
//! Personal progress and solved exercise sources are snapshotted to a separate
//! remote branch (`progress` by default) through a temporary git worktree, so
//! the working tree and current branch never switch. Auto-push spawns a
//! detached child process after local progress is saved; auto-pull runs when
//! `watch`/interactive mode starts.

use crate::model::{Progress, Status};
use crate::state::{now_millis, progress_path};
use std::fs::{self, File};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicU64, Ordering};
use std::time::{Duration, Instant};

const DEFAULT_BRANCH: &str = "progress";
const PROGRESS_REL: &str = ".tokio-exercises/progress.json";
const LOCK_STALE_SECS: u64 = 120;
const CHILD_ENV: &str = "TOKIO_EXERCISES_SYNC_CHILD";
const NO_SYNC_ENV: &str = "TOKIO_EXERCISES_NO_SYNC";

static TMP_COUNTER: AtomicU64 = AtomicU64::new(0);

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SyncMode {
    Auto,
    Push,
    Pull,
    AutoPush,
}

fn config_value(root: &Path, key: &str) -> Option<toml::Value> {
    // Local, git-ignored settings take precedence so clone recipients do not
    // inherit the author's auto-sync preference.
    for path in [
        root.join(".tokio-exercises/sync.toml"),
        root.join("tokio-exercises.toml"),
    ] {
        let Ok(text) = fs::read_to_string(&path) else {
            continue;
        };
        let Ok(value) = toml::from_str::<toml::Value>(&text) else {
            continue;
        };
        if let Some(found) = value.get("sync").and_then(|s| s.get(key)) {
            return Some(found.clone());
        }
    }
    None
}

/// Enable auto push/pull for this clone only (`.tokio-exercises/sync.toml`).
pub fn enable_auto(root: &Path) -> Result<String, String> {
    let branch = branch_name(root);
    let dir = root.join(".tokio-exercises");
    fs::create_dir_all(&dir).map_err(|e| format!("{} 생성 실패: {e}", dir.display()))?;
    let path = dir.join("sync.toml");
    let text = format!(
        "# Local-only sync settings (git-ignored).\n[sync]\nauto_push = true\nauto_pull = true\nbranch = \"{branch}\"\n"
    );
    fs::write(&path, text).map_err(|e| format!("{} 쓰기 실패: {e}", path.display()))?;
    Ok(format!(
        "자동 동기화를 활성화했습니다 ({}). 진행도 저장 시 origin/{branch}로 백그라운드 push, watch 시작 시 최신 원격 진행도 pull.",
        path.display()
    ))
}

fn branch_name(root: &Path) -> String {
    config_value(root, "branch")
        .and_then(|v| v.as_str().map(str::to_string))
        .unwrap_or_else(|| DEFAULT_BRANCH.to_string())
}

fn auto_push_enabled(root: &Path) -> bool {
    config_value(root, "auto_push")
        .and_then(|v| v.as_bool())
        .unwrap_or(false)
}

fn auto_pull_enabled(root: &Path) -> bool {
    config_value(root, "auto_pull")
        .and_then(|v| v.as_bool())
        .unwrap_or(false)
}

/// True when this clone has opted into both auto push and auto pull.
pub fn auto_enabled(root: &Path) -> bool {
    auto_push_enabled(root) && auto_pull_enabled(root)
}

fn is_child_process() -> bool {
    std::env::var_os(CHILD_ENV).is_some()
}

fn sync_disabled() -> bool {
    std::env::var_os(NO_SYNC_ENV).is_some()
}

fn clean_git_env(cmd: &mut Command) {
    cmd.env("GIT_TERMINAL_PROMPT", "0")
        .env("GIT_ASKPASS", "true");
}

/// Run git in `dir` with a hard timeout, capturing stdout/stderr as text.
fn git_at(dir: &Path, args: &[&str], timeout_secs: u64) -> Result<(bool, String, String), String> {
    let tmp_dir = dir.join(".tokio-exercises/tmp");
    let _ = fs::create_dir_all(&tmp_dir);
    let n = TMP_COUNTER.fetch_add(1, Ordering::SeqCst);
    let out_path = tmp_dir.join(format!("git-{}-{n}.out", std::process::id()));
    let err_path = tmp_dir.join(format!("git-{}-{n}.err", std::process::id()));
    let out_file = File::create(&out_path).map_err(|e| e.to_string())?;
    let err_file = File::create(&err_path).map_err(|e| e.to_string())?;

    let mut cmd = Command::new("git");
    cmd.arg("-C").arg(dir).args(args);
    clean_git_env(&mut cmd);
    cmd.stdin(Stdio::null())
        .stdout(Stdio::from(out_file))
        .stderr(Stdio::from(err_file));
    let mut child = cmd
        .spawn()
        .map_err(|e| format!("git을 실행하지 못했습니다: {e}"))?;

    let deadline = Instant::now() + Duration::from_secs(timeout_secs);
    let status = loop {
        match child.try_wait().map_err(|e| e.to_string())? {
            Some(status) => break status,
            None => {
                if Instant::now() >= deadline {
                    let _ = child.kill();
                    let _ = child.wait();
                    let _ = fs::remove_file(&out_path);
                    let _ = fs::remove_file(&err_path);
                    return Err(format!("git {} 이(가) {timeout_secs}초 안에 끝나지 않았습니다", args.join(" ")));
                }
                std::thread::sleep(Duration::from_millis(40));
            }
        }
    };

    let stdout = fs::read_to_string(&out_path).unwrap_or_default();
    let stderr = fs::read_to_string(&err_path).unwrap_or_default();
    let _ = fs::remove_file(&out_path);
    let _ = fs::remove_file(&err_path);
    Ok((status.success(), stdout, stderr))
}

/// Run git and return raw stdout bytes (used for `git show` of files).
fn git_raw_at(dir: &Path, args: &[&str]) -> Result<Vec<u8>, String> {
    let mut cmd = Command::new("git");
    cmd.arg("-C").arg(dir).args(args);
    clean_git_env(&mut cmd);
    let out = cmd
        .output()
        .map_err(|e| format!("git을 실행하지 못했습니다: {e}"))?;
    if !out.status.success() {
        return Err(format!(
            "git {} 실패: {}",
            args.join(" "),
            String::from_utf8_lossy(&out.stderr).trim()
        ));
    }
    Ok(out.stdout)
}

fn rev_parse(dir: &Path, spec: &str) -> Option<String> {
    let (ok, stdout, _) = git_at(dir, &["rev-parse", "--verify", "--quiet", spec], 10).ok()?;
    if ok {
        let sha = stdout.trim().to_string();
        if !sha.is_empty() {
            return Some(sha);
        }
    }
    None
}

pub fn is_git_repo(root: &Path) -> bool {
    root.join(".git").exists()
        && git_at(root, &["rev-parse", "--is-inside-work-tree"], 5)
            .map(|(ok, out, _)| ok && out.trim() == "true")
            .unwrap_or(false)
}

fn has_origin(root: &Path) -> bool {
    git_at(root, &["remote", "get-url", "origin"], 5)
        .map(|(ok, _, _)| ok)
        .unwrap_or(false)
}

/// Sorted relative paths of all learner source files (`exercises/*/*/src/lib.rs`).
pub fn learner_source_rels(root: &Path) -> Vec<String> {
    let mut rels = Vec::new();
    let Ok(chapters) = fs::read_dir(root.join("exercises")) else {
        return rels;
    };
    for chapter in chapters.flatten() {
        if !chapter.path().is_dir() {
            continue;
        }
        let Some(chapter_name) = chapter.file_name().to_str().map(str::to_string) else {
            continue;
        };
        let Ok(exercises) = fs::read_dir(chapter.path()) else {
            continue;
        };
        for ex in exercises.flatten() {
            if !ex.path().is_dir() {
                continue;
            }
            let Some(ex_name) = ex.file_name().to_str().map(str::to_string) else {
                continue;
            };
            let rel = format!("exercises/{chapter_name}/{ex_name}/src/lib.rs");
            if root.join(&rel).is_file() {
                rels.push(rel);
            }
        }
    }
    rels.sort();
    rels
}

fn read_progress_file(root: &Path) -> Option<Progress> {
    let text = fs::read_to_string(progress_path(root)).ok()?;
    serde_json::from_str(&text).ok()
}

fn has_activity(progress: &Progress) -> bool {
    progress.exercises.values().any(|e| {
        e.attempts > 0
            || e.status != Status::NotStarted
            || e.solution_viewed
            || !e.hints_used.is_empty()
    })
}

fn freshness(progress: &Progress) -> u64 {
    let entry_max = progress
        .exercises
        .values()
        .filter_map(|e| e.updated_at)
        .max()
        .map(|secs| secs.saturating_mul(1000))
        .unwrap_or(0);
    progress.saved_at_ms.unwrap_or(0).max(entry_max)
}

fn progress_summary(progress: &Progress, total: usize) -> String {
    let passed = progress
        .exercises
        .values()
        .filter(|e| e.status == Status::Passed)
        .count();
    let current = progress.current.as_deref().unwrap_or("?");
    format!("{passed}/{total} passed, current {current}")
}

struct SyncLock {
    path: PathBuf,
}

impl SyncLock {
    fn acquire(root: &Path, wait: Duration) -> Option<Self> {
        let path = root.join(".tokio-exercises/sync.lock");
        let _ = fs::create_dir_all(path.parent()?);
        let start = Instant::now();
        loop {
            match fs::OpenOptions::new().write(true).create_new(true).open(&path) {
                Ok(mut file) => {
                    use std::io::Write;
                    let _ = write!(file, "{}", std::process::id());
                    return Some(Self { path });
                }
                Err(err) if err.kind() == std::io::ErrorKind::AlreadyExists => {
                    let stale = fs::metadata(&path)
                        .ok()
                        .and_then(|m| m.modified().ok())
                        .and_then(|t| t.elapsed().ok())
                        .map(|d| d.as_secs() > LOCK_STALE_SECS)
                        .unwrap_or(false);
                    if stale {
                        let _ = fs::remove_file(&path);
                        continue;
                    }
                    if start.elapsed() >= wait {
                        return None;
                    }
                    std::thread::sleep(Duration::from_millis(80));
                }
                Err(_) => return None,
            }
        }
    }
}

impl Drop for SyncLock {
    fn drop(&mut self) {
        let _ = fs::remove_file(&self.path);
    }
}

struct WorktreeGuard {
    root: PathBuf,
    path: PathBuf,
}

impl Drop for WorktreeGuard {
    fn drop(&mut self) {
        let path = self.path.to_string_lossy().to_string();
        let _ = git_at(&self.root, &["worktree", "remove", "--force", &path], 15);
        let _ = git_at(&self.root, &["worktree", "prune"], 10);
        if self.path.exists() {
            let _ = fs::remove_dir_all(&self.path);
        }
    }
}

fn fetch_branch(root: &Path, branch: &str) -> Result<(), String> {
    let spec = format!("+refs/heads/{branch}:refs/remotes/origin/{branch}");
    let (ok, _, stderr) = git_at(root, &["fetch", "--quiet", "origin", &spec], 20)?;
    if ok {
        Ok(())
    } else {
        Err(format!(
            "origin/{branch}를 가져오지 못했습니다: {}",
            stderr.trim()
        ))
    }
}

fn remote_ref(branch: &str) -> String {
    format!("refs/remotes/origin/{branch}")
}

fn read_remote_progress(root: &Path, branch: &str) -> Option<Progress> {
    let spec = format!("{}:{PROGRESS_REL}", remote_ref(branch));
    let bytes = git_raw_at(root, &["show", &spec]).ok()?;
    serde_json::from_slice(&bytes).ok()
}

fn push_snapshot(root: &Path, branch: &str) -> Result<String, String> {
    if !is_git_repo(root) {
        return Err("git 저장소가 아닙니다.".to_string());
    }
    if !has_origin(root) {
        return Err("git origin 원격이 없습니다. `git remote add origin <url>` 후 다시 시도하세요.".to_string());
    }
    let progress_file = progress_path(root);
    let progress_text = fs::read_to_string(&progress_file).map_err(|e| {
        format!(
            "진행도 파일을 읽지 못했습니다 ({}): {e}",
            progress_file.display()
        )
    })?;
    let progress: Progress =
        serde_json::from_str(&progress_text).map_err(|e| format!("진행도 파싱 실패: {e}"))?;

    let lock = SyncLock::acquire(root, Duration::from_secs(25))
        .ok_or_else(|| "다른 동기화 작업이 진행 중입니다. 잠시 후 다시 시도하세요.".to_string())?;
    let _lock = lock;

    let _ = fetch_branch(root, branch);
    let base = rev_parse(root, &format!("{}^{{commit}}", remote_ref(branch)))
        .or_else(|| rev_parse(root, &format!("refs/heads/{branch}^{{commit}}")))
        .or_else(|| rev_parse(root, "HEAD^{commit}"))
        .ok_or_else(|| "기준 커밋을 찾지 못했습니다.".to_string())?;

    let wt = root.join(".tokio-exercises/sync-worktree");
    if wt.exists() {
        let wt_str = wt.to_string_lossy().to_string();
        let _ = git_at(root, &["worktree", "remove", "--force", &wt_str], 15);
        let _ = fs::remove_dir_all(&wt);
    }
    let _ = git_at(root, &["worktree", "prune"], 10);
    let wt_str = wt.to_string_lossy().to_string();
    let (ok, _, stderr) = git_at(root, &["worktree", "add", "--quiet", "--detach", &wt_str, &base], 30)?;
    if !ok {
        return Err(format!("임시 worktree 생성 실패: {}", stderr.trim()));
    }
    let guard = WorktreeGuard {
        root: root.to_path_buf(),
        path: wt.clone(),
    };

    let dst_progress = wt.join(PROGRESS_REL);
    if let Some(parent) = dst_progress.parent() {
        let _ = fs::create_dir_all(parent);
    }
    fs::write(&dst_progress, &progress_text).map_err(|e| format!("임시 진행도 쓰기 실패: {e}"))?;

    let sources = learner_source_rels(root);
    for rel in &sources {
        let src = root.join(rel);
        let Ok(bytes) = fs::read(&src) else {
            continue;
        };
        let dst = wt.join(rel);
        if let Some(parent) = dst.parent() {
            let _ = fs::create_dir_all(parent);
        }
        fs::write(&dst, bytes).map_err(|e| format!("임시 소스 쓰기 실패 ({rel}): {e}"))?;
    }

    let (ok, _, stderr) = git_at(
        &wt,
        &["add", "-f", "--", PROGRESS_REL, "exercises"],
        30,
    )?;
    if !ok {
        return Err(format!("git add 실패: {}", stderr.trim()));
    }
    let (clean, _, _) = git_at(&wt, &["diff", "--cached", "--quiet"], 10)?;
    if clean {
        // No diff against the base commit: still make sure the local branch ref exists.
        let _ = git_at(root, &["update-ref", &format!("refs/heads/{branch}"), &base], 10);
        return Ok("원격 진행도와 동일합니다.".to_string());
    }

    let message = format!("progress: {}", progress_summary(&progress, sources.len()));
    let (ok, _, stderr) = git_at(
        &wt,
        &[
            "-c",
            "user.name=tokio-exercises sync",
            "-c",
            "user.email=sync@localhost",
            "commit",
            "--quiet",
            "-m",
            &message,
        ],
        20,
    )?;
    if !ok {
        return Err(format!("git commit 실패: {}", stderr.trim()));
    }
    let sha = rev_parse(&wt, "HEAD^{commit}")
        .ok_or_else(|| "생성한 커밋을 찾지 못했습니다.".to_string())?;

    let (ok, _, stderr) = git_at(
        &wt,
        &["push", "--quiet", "origin", &format!("HEAD:refs/heads/{branch}")],
        30,
    )?;
    if !ok {
        return Err(format!(
            "origin/{branch}로 push하지 못했습니다: {}",
            stderr.trim()
        ));
    }
    let _ = git_at(root, &["update-ref", &format!("refs/heads/{branch}"), &sha], 10);
    drop(guard);
    Ok(format!(
        "진행도를 origin/{branch}에 저장했습니다 ({}).",
        message.trim_start_matches("progress: ")
    ))
}

/// Restore progress + learner sources from the remote progress branch.
/// `force` ignores freshness checks (explicit `sync --pull`).
fn pull_snapshot(root: &Path, branch: &str, force: bool) -> Result<String, String> {
    if !is_git_repo(root) {
        return Err("git 저장소가 아닙니다.".to_string());
    }
    if !has_origin(root) {
        return Err("git origin 원격이 없습니다.".to_string());
    }
    let lock = SyncLock::acquire(root, Duration::from_secs(25))
        .ok_or_else(|| "다른 동기화 작업이 진행 중입니다. 잠시 후 다시 시도하세요.".to_string())?;
    let _lock = lock;

    fetch_branch(root, branch)?;
    let remote = read_remote_progress(root, branch)
        .ok_or_else(|| format!("origin/{branch} 브랜치에 진행도가 없습니다."))?;

    let local = read_progress_file(root);
    if !force {
        let local_active = local.as_ref().map(has_activity).unwrap_or(false);
        if local_active {
            let local_progress = local.as_ref().unwrap();
            if freshness(local_progress) >= freshness(&remote) {
                return Ok("로컬 진행도가 원격보다 최신이거나 같아서 복원하지 않았습니다.".to_string());
            }
        }
    }

    let refspec = remote_ref(branch);
    let (ok, listing, stderr) = git_at(&root, &["ls-tree", "-r", "--name-only", &refspec], 15)?;
    if !ok {
        return Err(format!("원격 파일 목록을 읽지 못했습니다: {}", stderr.trim()));
    }
    let rels: Vec<String> = listing
        .lines()
        .filter(|line| {
            *line == PROGRESS_REL
                || (line.starts_with("exercises/") && line.ends_with("/src/lib.rs"))
        })
        .map(str::to_string)
        .collect();

    let backup_root = root
        .join(".tokio-exercises/backups")
        .join(format!("pull_{}_{}", now_millis(), std::process::id()));
    let mut backup_used: Option<PathBuf> = None;
    let mut updated = 0usize;

    for rel in &rels {
        let spec = format!("{refspec}:{rel}");
        let Ok(bytes) = git_raw_at(root, &["show", &spec]) else {
            continue;
        };
        let local_path = root.join(rel);
        let same = fs::read(&local_path)
            .map(|current| current == bytes)
            .unwrap_or(false);
        if same {
            continue;
        }
        if local_path.is_file() {
            let backup_path = backup_root.join(rel);
            if let Some(parent) = backup_path.parent() {
                let _ = fs::create_dir_all(parent);
            }
            if fs::copy(&local_path, &backup_path).is_ok() {
                backup_used = Some(backup_root.clone());
            }
        }
        if let Some(parent) = local_path.parent() {
            let _ = fs::create_dir_all(parent);
        }
        // fs::write updates mtime, so Cargo recompiles the restored source.
        fs::write(&local_path, &bytes).map_err(|e| format!("복원 실패 ({rel}): {e}"))?;
        updated += 1;
    }

    let backup_note = backup_used
        .map(|p| format!(", 덮어쓴 로컬 파일 백업: {}", p.display()))
        .unwrap_or_default();
    Ok(format!(
        "origin/{branch}에서 진행도를 복원했습니다 ({updated}개 파일 갱신{backup_note}). 현재 상태: {}",
        progress_summary(&remote, learner_source_rels(root).len())
    ))
}

fn push_if_local_newer(root: &Path, branch: &str) -> Result<String, String> {
    if !is_git_repo(root) || !has_origin(root) {
        return Err("git origin 원격이 없습니다.".to_string());
    }
    let Some(local) = read_progress_file(root) else {
        return Ok("".to_string());
    };
    if !has_activity(&local) {
        return Ok("".to_string());
    }
    let _ = fetch_branch(root, branch);
    if let Some(remote) = read_remote_progress(root, branch) {
        if has_activity(&remote) && freshness(&remote) > freshness(&local) {
            return Ok("원격 진행도가 더 최신이라 push를 건너뛰었습니다.".to_string());
        }
    }
    push_snapshot(root, branch)
}

fn pull_if_remote_newer(root: &Path, branch: &str) -> Result<String, String> {
    if !is_git_repo(root) || !has_origin(root) {
        return Ok("".to_string());
    }
    let _ = fetch_branch(root, branch);
    let Some(remote) = read_remote_progress(root, branch) else {
        return Ok("".to_string());
    };
    if !has_activity(&remote) {
        return Ok("".to_string());
    }
    if let Some(local) = read_progress_file(root) {
        if has_activity(&local) && freshness(&local) >= freshness(&remote) {
            return Ok("".to_string());
        }
    }
    pull_snapshot(root, branch, true)
}

/// High level entry used by the `sync` CLI command and auto-push child.
pub fn run_sync(root: &Path, mode: SyncMode) -> Result<String, String> {
    let branch = branch_name(root);
    match mode {
        SyncMode::Push => push_snapshot(root, &branch),
        SyncMode::Pull => pull_snapshot(root, &branch, true),
        SyncMode::AutoPush => push_if_local_newer(root, &branch),
        SyncMode::Auto => {
            if !is_git_repo(root) {
                return Err("git 저장소가 아닙니다.".to_string());
            }
            if !has_origin(root) {
                return Err("git origin 원격이 없습니다. `git remote add origin <url>` 후 다시 시도하세요.".to_string());
            }
            let fetched = fetch_branch(root, &branch).is_ok();
            let remote = if fetched {
                read_remote_progress(root, &branch)
            } else {
                None
            };
            let local = read_progress_file(root);
            let local_active = local.as_ref().map(has_activity).unwrap_or(false);
            match (&remote, &local) {
                (Some(remote), _) if has_activity(remote) => {
                    let local_fresh = local.as_ref().map(freshness).unwrap_or(0);
                    let remote_fresh = freshness(remote);
                    if local_active && local_fresh > remote_fresh {
                        push_snapshot(root, &branch)
                    } else if local_active && local_fresh == remote_fresh {
                        Ok("이미 최신 상태입니다.".to_string())
                    } else {
                        pull_snapshot(root, &branch, true)
                    }
                }
                (None, Some(_)) if local_active => push_snapshot(root, &branch),
                (Some(_), _) => pull_snapshot(root, &branch, true),
                _ => Ok("동기화할 진행 기록이 없습니다.".to_string()),
            }
        }
    }
}

/// Called before `watch`/interactive mode loads progress. Silent best-effort.
pub fn auto_pull_on_start(root: &Path) {
    if is_child_process() || sync_disabled() || !auto_pull_enabled(root) {
        return;
    }
    let branch = branch_name(root);
    let _ = pull_if_remote_newer(root, &branch);
}

/// Spawn a detached `sync --auto-push --quiet` child after progress is saved.
pub fn spawn_auto_push(root: &Path) {
    if is_child_process() || sync_disabled() || !auto_push_enabled(root) {
        return;
    }
    if !is_git_repo(root) || !has_origin(root) {
        return;
    }
    let Ok(exe) = std::env::current_exe() else {
        return;
    };
    let _ = Command::new(exe)
        .args(["sync", "--auto-push", "--quiet"])
        .env("TOKIO_EXERCISES_ROOT", root)
        .env(CHILD_ENV, "1")
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .spawn();
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::atomic::AtomicU32;

    static TEST_COUNTER: AtomicU32 = AtomicU32::new(0);

    fn git(dir: &Path, args: &[&str]) -> String {
        let out = Command::new("git")
            .arg("-C")
            .arg(dir)
            .args(["-c", "user.name=test", "-c", "user.email=test@example.com"])
            .args(args)
            .output()
            .expect("git runs");
        assert!(
            out.status.success(),
            "git {:?} failed: {}",
            args,
            String::from_utf8_lossy(&out.stderr)
        );
        String::from_utf8_lossy(&out.stdout).trim().to_string()
    }

    fn make_repo(root: &Path) -> PathBuf {
        fs::create_dir_all(root.join("exercises/00_c/001_demo/src")).unwrap();
        fs::write(root.join("exercises/00_c/001_demo/src/lib.rs"), "// stub\n").unwrap();
        fs::write(root.join("tokio-exercises.toml"), "[sync]\nauto_push = false\nauto_pull = false\nbranch = \"progress\"\n").unwrap();
        let bare = root.with_extension("remote.git");
        fs::create_dir_all(&bare).unwrap();
        git(&bare, &["init", "--bare", "--quiet", "--initial-branch=main"]);
        git(root, &["init", "--quiet", "-b", "main"]);
        git(root, &["add", "-A"]);
        git(root, &["commit", "--quiet", "-m", "init"]);
        git(root, &["remote", "add", "origin", bare.to_str().unwrap()]);
        git(root, &["push", "--quiet", "-u", "origin", "main"]);
        bare
    }

    fn temp_root(tag: &str) -> PathBuf {
        let n = TEST_COUNTER.fetch_add(1, Ordering::SeqCst);
        let dir = std::env::temp_dir().join(format!("tokio-sync-test-{tag}-{}-{n}", std::process::id()));
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        dir
    }

    fn progress_with_attempt() -> Progress {
        let mut p = Progress::default();
        p.current = Some("001".into());
        let entry = p.entry("001");
        entry.status = Status::InProgress;
        entry.attempts = 1;
        entry.last_result = Some("failed".into());
        p
    }

    #[test]
    fn push_then_pull_roundtrip_restores_progress_and_source() {
        let root_a = temp_root("a");
        let bare = make_repo(&root_a);
        fs::write(root_a.join("exercises/00_c/001_demo/src/lib.rs"), "// solved on A\n").unwrap();
        let progress = progress_with_attempt();
        crate::state::save_progress(&root_a, &progress).unwrap();

        let msg = run_sync(&root_a, SyncMode::Push).expect("push works");
        assert!(msg.contains("origin/progress"), "{msg}");
        // main stays clean, progress branch exists remotely
        let branches = git(&bare, &["branch", "--list"]);
        assert!(branches.contains("progress"), "{branches}");

        // Simulate machine B: clone main (clean), then sync pull.
        let root_b = root_a.with_extension("clone");
        let _ = fs::remove_dir_all(&root_b);
        git(
            root_a.parent().unwrap(),
            &["clone", "--quiet", bare.to_str().unwrap(), root_b.to_str().unwrap()],
        );
        assert_eq!(
            fs::read_to_string(root_b.join("exercises/00_c/001_demo/src/lib.rs")).unwrap(),
            "// stub\n"
        );
        assert!(!progress_path(&root_b).exists());

        let msg = run_sync(&root_b, SyncMode::Pull).expect("pull works");
        assert!(msg.contains("복원"), "{msg}");
        assert_eq!(
            fs::read_to_string(root_b.join("exercises/00_c/001_demo/src/lib.rs")).unwrap(),
            "// solved on A\n"
        );
        let restored = read_progress_file(&root_b).unwrap();
        assert_eq!(restored.current.as_deref(), Some("001"));
        assert_eq!(restored.get("001").attempts, 1);

        let _ = fs::remove_dir_all(&root_a);
        let _ = fs::remove_dir_all(&root_b);
        let _ = fs::remove_dir_all(&bare);
    }

    #[test]
    fn auto_push_skips_when_remote_is_newer() {
        let root_a = temp_root("newer-a");
        let bare = make_repo(&root_a);
        let mut p = progress_with_attempt();
        p.entry("001").attempts = 5;
        crate::state::save_progress(&root_a, &p).unwrap();
        run_sync(&root_a, SyncMode::Push).unwrap();

        let root_b = root_a.with_extension("clone");
        let _ = fs::remove_dir_all(&root_b);
        git(
            root_a.parent().unwrap(),
            &["clone", "--quiet", bare.to_str().unwrap(), root_b.to_str().unwrap()],
        );
        run_sync(&root_b, SyncMode::Pull).unwrap();
        // Machine B makes an older local save (attempts=1, saved_at forced older).
        let mut local = progress_with_attempt();
        local.saved_at_ms = Some(1);
        crate::state::save_progress(&root_b, &local).unwrap();
        let text = fs::read_to_string(progress_path(&root_b)).unwrap();
        let mut value: serde_json::Value = serde_json::from_str(&text).unwrap();
        value["saved_at_ms"] = serde_json::json!(1);
        fs::write(progress_path(&root_b), serde_json::to_string_pretty(&value).unwrap()).unwrap();

        let msg = run_sync(&root_b, SyncMode::AutoPush).unwrap();
        assert!(msg.contains("건너뛰"), "{msg}");

        let _ = fs::remove_dir_all(&root_a);
        let _ = fs::remove_dir_all(&root_b);
        let _ = fs::remove_dir_all(&bare);
    }
}
