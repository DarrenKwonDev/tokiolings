use crate::content::{chapters, file_hash, find_exercise, find_root, load_exercises, normalize_id};
use crate::model::{ChapterInfo, Exercise, Progress, Status};
use crate::runner::{build_output_block, run_workspace_exercise, RunReport};
use crate::state::{
    apply_check, ensure_current, load_progress, mark_skipped, mark_solution_viewed, next_target,
    now_secs, progress_path, record_hint, reset_entry, sync_reviews, unresolved,
};
use crate::sync::{self, SyncMode};
use crate::ui::{
    build_exercise_lines, build_hint_lines, build_list_lines, build_review_lines,
    build_watch_lines, chapter_stats, progress_bar, watch_paint, width_of, WatchStyle,
};
use crate::verify;
use std::fs;
use std::io::{self, IsTerminal, Write};
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::Duration;

pub const COMPILE_TIMEOUT: Duration = Duration::from_secs(300);
pub const TEST_TIMEOUT: Duration = Duration::from_secs(10);

pub struct Ctx {
    pub root: PathBuf,
    pub exercises: Vec<Exercise>,
    pub chapters: Vec<ChapterInfo>,
    pub progress: Progress,
    pub width: usize,
}

fn term_width() -> usize {
    if let Ok(cols) = std::env::var("COLUMNS") {
        if let Ok(n) = cols.parse::<usize>() {
            if n >= 40 {
                return n.min(crate::ui::BODY_WIDTH_CAP);
            }
        }
    }
    if io::stdout().is_terminal() {
        100
    } else {
        98
    }
}

pub fn load_ctx(mutate: bool) -> Result<Ctx, String> {
    let root = find_root()?;
    let exercises = load_exercises(&root)?;
    let (mut progress, warning) = load_progress(&root);
    if let Some(w) = warning {
        eprintln!("경고: {w}");
    }
    let mut changed = sync_reviews(&root, &exercises, &mut progress);
    changed |= ensure_current(&exercises, &mut progress);
    if mutate && changed {
        crate::state::persist_progress(&root, &progress)?;
    }
    let chapters = chapters(&exercises);
    Ok(Ctx {
        root,
        exercises,
        chapters,
        progress,
        width: term_width(),
    })
}

impl Ctx {
    pub fn save(&self) -> Result<(), String> {
        crate::state::persist_progress(&self.root, &self.progress)
    }

    fn resolve_index(&self, id_opt: Option<&str>) -> Result<usize, String> {
        let id = match id_opt {
            Some(raw) => normalize_id(raw)
                .ok_or_else(|| format!("문제 번호가 올바르지 않습니다: {raw:?}"))?,
            None => self.progress.current.clone().ok_or_else(|| {
                "현재 문제가 없습니다. `list` 또는 `next`를 먼저 실행하세요.".to_string()
            })?,
        };
        let idx = self
            .exercises
            .iter()
            .position(|e| e.id == id)
            .ok_or_else(|| format!("존재하지 않는 문제 번호입니다: {id}"))?;
        Ok(idx)
    }

    fn set_current(&mut self, id: &str) {
        if self.progress.current.as_deref() != Some(id) {
            self.progress.current = Some(id.to_string());
        }
    }

    pub fn current_index(&self) -> usize {
        self.progress
            .current
            .as_deref()
            .and_then(|id| self.exercises.iter().position(|e| e.id == id))
            .unwrap_or(0)
    }
}

fn print_lines(lines: &[String]) {
    let mut out = io::stdout().lock();
    for line in lines {
        let _ = writeln!(out, "{line}");
    }
    let _ = out.flush();
}

fn review_lines(ex: &Exercise, width: usize) -> Vec<String> {
    let mut v = vec![String::new()];
    v.extend(build_review_lines(ex, width));
    v
}

fn cmd_list(ctx: &Ctx) {
    print_lines(&build_list_lines(
        &ctx.exercises,
        &ctx.chapters,
        &ctx.progress,
        ctx.width,
    ));
}

fn cmd_status(ctx: &Ctx) {
    let total = ctx.exercises.len();
    let passed = ctx
        .exercises
        .iter()
        .filter(|e| ctx.progress.get(&e.id).status == Status::Passed)
        .count();
    let attempts: u32 = ctx.progress.exercises.values().map(|p| p.attempts).sum();
    let mut lines = Vec::new();
    lines.push("Tokio Exercises - Status".to_string());
    lines.push(String::new());
    lines.push(format!(
        "전체 진행도   [{}]  {}/{} ({}%)",
        progress_bar(passed, total, 24),
        passed,
        total,
        if total == 0 { 0 } else { passed * 100 / total }
    ));
    match ctx
        .progress
        .current
        .as_deref()
        .and_then(|id| find_exercise(&ctx.exercises, id))
    {
        Some(ex) => lines.push(format!(
            "현재 문제     {} - {} ({})",
            ex.id,
            ex.title,
            ctx.progress.get(&ex.id).status.label()
        )),
        None => lines.push("현재 문제     없음".to_string()),
    }
    lines.push(format!("총 시도 횟수  {attempts}"));
    let solution_viewed = ctx
        .exercises
        .iter()
        .filter(|e| ctx.progress.get(&e.id).solution_viewed)
        .count();
    lines.push(format!("정답 열람     {solution_viewed}"));
    lines.push(String::new());
    lines.push("챕터별 진행도".to_string());
    let stats = chapter_stats(&ctx.exercises, &ctx.chapters, &ctx.progress);
    let max_title = stats.iter().map(|(t, _, _)| width_of(t)).max().unwrap_or(0);
    for (title, done, ctotal) in stats {
        let pad = max_title.saturating_sub(width_of(&title));
        lines.push(format!(
            "  {title}{}  [{}]  {done}/{ctotal}",
            " ".repeat(pad),
            progress_bar(done, ctotal, 12)
        ));
    }
    lines.push(String::new());
    lines.push("상태별 문제 수".to_string());
    for status in [
        Status::Passed,
        Status::NeedsReview,
        Status::InProgress,
        Status::NotStarted,
        Status::Skipped,
    ] {
        let count = ctx
            .exercises
            .iter()
            .filter(|e| ctx.progress.get(&e.id).status == status)
            .count();
        lines.push(format!(
            "  {:<12} {:<14} {}",
            status.label(),
            status.korean(),
            count
        ));
    }
    lines.push(String::new());
    lines.push(format!(
        "진행도 파일  {}",
        progress_path(&ctx.root).display()
    ));
    print_lines(&lines);
}

fn do_next(ctx: &mut Ctx, forward: bool) -> Result<(), String> {
    let target = next_target(
        &ctx.exercises,
        &ctx.progress,
        ctx.progress.current.as_deref(),
        forward,
    );
    match target {
        Some(id) => {
            ctx.progress.current = Some(id.clone());
            ctx.save()?;
            let idx = ctx.resolve_index(Some(&id))?;
            let ex = ctx.exercises[idx].clone();
            let lines =
                build_exercise_lines(&ctx.exercises, &ex, &ctx.progress, None, None, ctx.width);
            print_lines(&lines);
            Ok(())
        }
        None => {
            let done = ctx
                .exercises
                .iter()
                .filter(|e| ctx.progress.get(&e.id).status == Status::Passed)
                .count();
            println!(
                "모든 문제를 통과했습니다 ({done}/{}). `status`로 진행도를 확인하세요.",
                ctx.exercises.len()
            );
            Ok(())
        }
    }
}

fn prepare_current(ctx: &mut Ctx, id_opt: Option<&str>) -> Result<Exercise, String> {
    let idx = ctx.resolve_index(id_opt)?;
    let ex = ctx.exercises[idx].clone();
    ctx.set_current(&ex.id);
    ctx.save()?;
    Ok(ex)
}

fn apply_report_to_progress(ctx: &mut Ctx, ex: &Exercise, report: &RunReport, command: &str) {
    let passed = report.all_expected_passed(&ex.tests);
    let records = report.records(&ex.tests);
    let label = report.outcome_label(passed);
    let _ = command;
    let hash = file_hash(&ex.source_path());
    apply_check(&mut ctx.progress, ex, passed, records, label, hash);
}

fn run_and_show(ctx: &mut Ctx, id_opt: Option<&str>, command: &str) -> Result<bool, String> {
    let ex = prepare_current(ctx, id_opt)?;
    if command == "CHECK" {
        eprintln!("채점 중... ({} - {})", ex.id, ex.title);
        io::stderr().flush().ok();
    }
    let report = run_workspace_exercise(
        &ctx.root,
        &ex,
        command == "RUN",
        TEST_TIMEOUT,
        COMPILE_TIMEOUT,
    )?;
    let block = build_output_block(&report, &ex, command);
    if command == "CHECK" {
        apply_report_to_progress(ctx, &ex, &report, command);
        ctx.save()?;
        let passed = ctx.progress.get(&ex.id).status == Status::Passed;
        let lines = build_exercise_lines(
            &ctx.exercises,
            &ex,
            &ctx.progress,
            Some(&block),
            None,
            ctx.width,
        );
        print_lines(&lines);
        if passed {
            let mut review = review_lines(&ex, ctx.width);
            review.push(String::new());
            review.push("`next` 명령으로 다음 미해결 문제로 이동할 수 있습니다.".to_string());
            print_lines(&review);
        }
        Ok(passed)
    } else {
        let ok = report.compiled && !report.timed_out && report.exit_success;
        let lines = build_exercise_lines(
            &ctx.exercises,
            &ex,
            &ctx.progress,
            Some(&block),
            None,
            ctx.width,
        );
        print_lines(&lines);
        Ok(ok)
    }
}

fn do_hint(ctx: &mut Ctx, id_opt: Option<&str>, level_opt: Option<u32>) -> Result<(), String> {
    let idx = ctx.resolve_index(id_opt)?;
    let ex = ctx.exercises[idx].clone();
    if id_opt.is_some() {
        ctx.set_current(&ex.id);
    }
    let max_level = ex.hints.len() as u32;
    if max_level == 0 {
        println!("이 문제에는 힌트가 없습니다.");
        return Ok(());
    }
    let entry = ctx.progress.get(&ex.id);
    let next_level = entry
        .hints_used
        .iter()
        .copied()
        .max()
        .unwrap_or(0)
        .saturating_add(1)
        .min(max_level);
    let level = level_opt.unwrap_or(next_level).clamp(1, max_level);
    record_hint(&mut ctx.progress, &ex.id, level);
    ctx.save()?;
    print_lines(&build_hint_lines(&ex, level, ctx.width));
    Ok(())
}

fn hint_from_tokens(ctx: &mut Ctx, args: &[&str]) -> Result<(), String> {
    let is_current_alias = |raw: &str| matches!(raw, "current" | "here" | "-");
    match args {
        [] => do_hint(ctx, None, None),
        [raw] if is_current_alias(raw) => do_hint(ctx, None, None),
        [raw] => {
            // A single number is treated as an exercise id when it exists (all ids are 1..=100).
            // Use `hint <id> <level>` or `hint current <level>` to ask for a specific level.
            let is_existing_id = normalize_id(raw)
                .and_then(|id| find_exercise(&ctx.exercises, &id).map(|_| ()))
                .is_some();
            if is_existing_id {
                do_hint(ctx, Some(raw), None)
            } else if let Ok(level) = raw.parse::<u32>() {
                do_hint(ctx, None, Some(level))
            } else {
                do_hint(ctx, Some(raw), None)
            }
        }
        [raw, level_raw] => {
            let level: u32 = level_raw
                .parse()
                .map_err(|_| format!("힌트 단계는 숫자여야 합니다: {level_raw:?}"))?;
            if is_current_alias(raw) {
                do_hint(ctx, None, Some(level))
            } else {
                do_hint(ctx, Some(raw), Some(level))
            }
        }
        _ => Err("사용법: hint [문제번호|current] [단계]".to_string()),
    }
}

fn backup_source(root: &Path, ex: &Exercise) -> Result<PathBuf, String> {
    let backups = root.join(".tokio-exercises/backups");
    fs::create_dir_all(&backups).map_err(|e| format!("백업 디렉터리 생성 실패: {e}"))?;
    let ts = now_secs();
    let mut path = backups.join(format!("{}_{}.rs", ex.id, ts));
    let mut n = 1;
    while path.exists() {
        path = backups.join(format!("{}_{}_{}.rs", ex.id, ts, n));
        n += 1;
    }
    let src = ex.source_path();
    if src.is_file() {
        fs::copy(&src, &path).map_err(|e| format!("백업 실패: {e}"))?;
    } else {
        fs::write(&path, b"").map_err(|e| format!("백업 실패: {e}"))?;
    }
    Ok(path)
}

fn restore_exercise(root: &Path, ex: &Exercise, backups: &mut Vec<PathBuf>) -> Result<(), String> {
    let backup = backup_source(root, ex)?;
    backups.push(backup);
    let template = ex.template_source(root);
    let test_template = ex.template_test(root);
    if !template.is_file() {
        return Err(format!("원본 템플릿이 없습니다: {}", template.display()));
    }
    fs::create_dir_all(ex.dir.join("src")).map_err(|e| e.to_string())?;
    fs::create_dir_all(ex.dir.join("tests")).map_err(|e| e.to_string())?;
    // Use read + write instead of fs::copy: on macOS fs::copy preserves the
    // template's old mtime, which can make Cargo think a previously compiled
    // artifact (built from the learner's edited file) is still fresh.
    let source_bytes = fs::read(&template)
        .map_err(|e| format!("템플릿을 읽지 못했습니다 ({}): {e}", template.display()))?;
    fs::write(ex.source_path(), source_bytes).map_err(|e| format!("소스 복원 실패: {e}"))?;
    if test_template.is_file() {
        let test_bytes = fs::read(&test_template).map_err(|e| {
            format!(
                "테스트 템플릿을 읽지 못했습니다 ({}): {e}",
                test_template.display()
            )
        })?;
        fs::write(ex.test_path(), test_bytes).map_err(|e| format!("테스트 사본 복원 실패: {e}"))?;
    }
    Ok(())
}

fn do_reset(ctx: &mut Ctx, id_opt: Option<&str>, all: bool) -> Result<(), String> {
    if all {
        let mut backups = Vec::new();
        for ex in ctx.exercises.clone() {
            restore_exercise(&ctx.root, &ex, &mut backups)?;
            reset_entry(&mut ctx.progress, &ex.id);
        }
        ctx.progress.current = ctx.exercises.first().map(|e| e.id.clone());
        ctx.save()?;
        println!("모든 문제를 최초 상태로 복원했습니다. ({})", backups.len());
        println!(
            "백업 위치: {}",
            ctx.root.join(".tokio-exercises/backups").display()
        );
        return Ok(());
    }
    let idx = ctx.resolve_index(id_opt)?;
    let ex = ctx.exercises[idx].clone();
    let mut backups = Vec::new();
    restore_exercise(&ctx.root, &ex, &mut backups)?;
    reset_entry(&mut ctx.progress, &ex.id);
    if ctx.progress.current.is_none() {
        ctx.progress.current = Some(ex.id.clone());
    }
    ctx.save()?;
    println!("Exercise {} 를 최초 상태로 복원했습니다.", ex.id);
    println!("진행 기록(시도 횟수, 힌트, 통과 상태)도 초기화했습니다.");
    if let Some(backup) = backups.first() {
        println!("이전 코드 백업: {}", backup.display());
    }
    Ok(())
}

fn do_skip(ctx: &mut Ctx, id_opt: Option<&str>, skipped: bool) -> Result<(), String> {
    let idx = ctx.resolve_index(id_opt)?;
    let ex = ctx.exercises[idx].clone();
    mark_skipped(&mut ctx.progress, &ex.id, skipped);
    ctx.save()?;
    if skipped {
        println!(
            "Exercise {} 를 건너뜀(Skipped)으로 표시했습니다. `next`로 다음 미해결 문제로 이동하세요.",
            ex.id
        );
    } else {
        println!(
            "Exercise {} 의 건너뜀 표시를 해제했습니다. 현재 상태: {}",
            ex.id,
            ctx.progress.get(&ex.id).status.label()
        );
    }
    Ok(())
}

fn do_goto(ctx: &mut Ctx, id_opt: Option<&str>) -> Result<(), String> {
    let Some(raw) = id_opt else {
        return Err("사용법: goto <문제번호>  (예: goto 042, goto 101)".to_string());
    };
    let idx = ctx.resolve_index(Some(raw))?;
    let ex = ctx.exercises[idx].clone();
    ctx.set_current(&ex.id);
    ctx.save()?;
    let lines = build_exercise_lines(&ctx.exercises, &ex, &ctx.progress, None, None, ctx.width);
    print_lines(&lines);
    Ok(())
}

fn do_solution(ctx: &mut Ctx, id_opt: Option<&str>) -> Result<(), String> {
    let idx = ctx.resolve_index(id_opt)?;
    let ex = ctx.exercises[idx].clone();
    if id_opt.is_some() {
        ctx.set_current(&ex.id);
    }
    mark_solution_viewed(&mut ctx.progress, &ex.id);
    ctx.save()?;
    let path = ex.solution_path(&ctx.root);
    let text = fs::read_to_string(&path).map_err(|e| {
        format!(
            "Reference Solution을 읽지 못했습니다 ({}): {e}",
            path.display()
        )
    })?;
    println!(
        "// Reference Solution for Exercise {} - {} (명시적 요청으로 표시합니다)",
        ex.id, ex.title
    );
    println!("// 파일: solutions/{}.rs", ex.stem());
    println!();
    println!("{text}");
    Ok(())
}

pub(crate) fn editor_command(file: &Path) -> Command {
    let editor = std::env::var("VISUAL")
        .or_else(|_| std::env::var("EDITOR"))
        .unwrap_or_else(|_| "vi".to_string());
    let mut cmd = Command::new("sh");
    cmd.arg("-c")
        .arg(format!("{editor} \"$1\""))
        .arg("sh")
        .arg(file);
    cmd
}

fn run_editor(ctx: &mut Ctx, id_opt: Option<&str>) -> Result<PathBuf, String> {
    let ex = prepare_current(ctx, id_opt)?;
    let file = ex.source_path();
    let status = editor_command(&file)
        .status()
        .map_err(|e| format!("에디터를 실행하지 못했습니다: {e}"))?;
    if !status.success() {
        eprintln!("에디터가 정상 종료되지 않았습니다 (status: {status}).");
    }
    Ok(file)
}

fn do_edit(ctx: &mut Ctx, id_opt: Option<&str>) -> Result<(), String> {
    let file = run_editor(ctx, id_opt)?;
    println!("편집 완료: {}", file.display());
    println!("`cargo run -- watch`를 실행해 두면 저장할 때마다 자동 채점되고, 통과하면 다음 문제로 자동 이동합니다.");
    Ok(())
}

fn do_lesson(ctx: &mut Ctx, arg: Option<&str>) -> Result<(), String> {
    let chapter_dir = match arg {
        Some(raw) => {
            if let Some(id) = normalize_id(raw) {
                if let Some(ex) = find_exercise(&ctx.exercises, &id) {
                    ex.chapter_dir.clone()
                } else {
                    raw.to_string()
                }
            } else {
                raw.to_string()
            }
        }
        None => {
            let idx = ctx.resolve_index(None)?;
            ctx.exercises[idx].chapter_dir.clone()
        }
    };
    let matches: Vec<&ChapterInfo> = ctx
        .chapters
        .iter()
        .filter(|c| {
            c.dir == chapter_dir || c.number == chapter_dir || c.dir.starts_with(&chapter_dir)
        })
        .collect();
    let Some(chapter) = matches.first() else {
        return Err(format!(
            "챕터를 찾지 못했습니다: {chapter_dir}. 예: `lesson 04` 또는 `lesson 001`"
        ));
    };
    let path = ctx.root.join("lessons").join(format!("{}.md", chapter.dir));
    let text = fs::read_to_string(&path)
        .map_err(|e| format!("레슨 파일을 읽지 못했습니다 ({}): {e}", path.display()))?;
    println!("{text}");
    Ok(())
}

fn cmd_check_all(ctx: &mut Ctx) -> Result<(), String> {
    let total = ctx.exercises.len();
    let mut passed_count = 0usize;
    let mut failed: Vec<(String, String)> = Vec::new();
    let mut lines = Vec::new();
    for ex in ctx.exercises.clone() {
        let report = run_workspace_exercise(&ctx.root, &ex, false, TEST_TIMEOUT, COMPILE_TIMEOUT)?;
        let passed = report.all_expected_passed(&ex.tests);
        let records = report.records(&ex.tests);
        let label = report.outcome_label(passed);
        let hash = file_hash(&ex.source_path());
        apply_check(&mut ctx.progress, &ex, passed, records, label, hash);
        ctx.save()?;
        if passed {
            passed_count += 1;
            lines.push(format!("  PASS  {}  {}", ex.id, ex.title));
        } else {
            let reason = match label {
                "compile_error" => "컴파일 실패",
                "timeout" => "시간 초과",
                _ => "테스트 실패",
            };
            lines.push(format!("  FAIL  {}  {}  ({reason})", ex.id, ex.title));
            failed.push((ex.id.clone(), reason.to_string()));
        }
    }
    let mut out = Vec::new();
    out.push(format!(
        "전체 재채점 완료  [{}]  {}/{}",
        progress_bar(passed_count, total, 24),
        passed_count,
        total
    ));
    out.push(String::new());
    out.extend(lines);
    if !failed.is_empty() {
        out.push(String::new());
        out.push(format!(
            "실패한 문제가 {}개 있습니다. `cargo run -- check <번호>`로 전체 에러를 확인하세요.",
            failed.len()
        ));
    }
    print_lines(&out);
    Ok(())
}

/// Pick the exercise `watch` should start on. Without an explicit id: stay on
/// the current exercise if it still needs work, otherwise jump to the next
/// unresolved one. Returns Ok(None) when there is nothing left to solve.
fn resolve_watch_start(ctx: &mut Ctx, id_opt: Option<&str>) -> Result<Option<Exercise>, String> {
    if id_opt.is_some() {
        return Ok(Some(prepare_current(ctx, id_opt)?));
    }
    let cur_id = ctx.progress.current.clone();
    let cur_unresolved = cur_id
        .as_deref()
        .map(|id| unresolved(ctx.progress.get(id).status))
        .unwrap_or(false);
    if cur_unresolved {
        return Ok(Some(prepare_current(ctx, None)?));
    }
    match next_target(&ctx.exercises, &ctx.progress, cur_id.as_deref(), true) {
        Some(id) => {
            let idx = ctx.resolve_index(Some(&id))?;
            let ex = ctx.exercises[idx].clone();
            ctx.set_current(&ex.id);
            ctx.save()?;
            Ok(Some(ex))
        }
        None => Ok(None),
    }
}

/// rustlings-style watch loop: grade the current file whenever it changes.
/// When it passes, show the review, move `current` to the next unresolved
/// exercise and keep watching the new file.
fn cmd_watch(ctx: &mut Ctx, id_opt: Option<&str>) -> Result<(), String> {
    let Some(mut ex) = resolve_watch_start(ctx, id_opt)? else {
        println!("모든 문제를 통과했습니다. `status`로 진행도를 확인하세요.");
        return Ok(());
    };
    let interactive_tty = io::stdout().is_terminal();
    let ansi = interactive_tty
        && std::env::var_os("NO_COLOR").is_none()
        && std::env::var("TERM").map(|t| t != "dumb").unwrap_or(true);
    let style = WatchStyle {
        ansi,
        links: interactive_tty,
    };
    let mut grade_now = true;

    loop {
        // Capture the hash *before* grading. If the file is saved again while
        // cargo is still building, the poll below sees the difference and
        // grades the newer version too.
        let last_hash = file_hash(&ex.source_path());

        if grade_now {
            if interactive_tty {
                print!("\x1b[2J\x1b[H");
                println!("채점 중... ({} - {})", ex.id, ex.title);
                io::stdout().flush().ok();
            }
            let report =
                run_workspace_exercise(&ctx.root, &ex, false, TEST_TIMEOUT, COMPILE_TIMEOUT)?;
            let block = build_output_block(&report, &ex, "CHECK");
            apply_report_to_progress(ctx, &ex, &report, "CHECK");
            ctx.save()?;

            let ex_now = ctx
                .exercises
                .iter()
                .find(|e| e.id == ex.id)
                .cloned()
                .unwrap_or_else(|| ex.clone());
            if ctx.progress.get(&ex.id).status != Status::Passed {
                // Failure: replace the "채점 중..." line with the error screen.
                if interactive_tty {
                    print!("\x1b[2J\x1b[H");
                    io::stdout().flush().ok();
                }
                print_lines(&build_watch_lines(
                    &ctx.exercises,
                    &ex_now,
                    &ctx.progress,
                    Some(&block),
                    None,
                    ctx.width,
                    style,
                ));
                io::stdout().flush().ok();
            } else {
                match next_target(&ctx.exercises, &ctx.progress, Some(&ex.id), true) {
                    Some(next_id) => {
                        let idx = ctx.resolve_index(Some(&next_id))?;
                        let next_ex = ctx.exercises[idx].clone();
                        ctx.set_current(&next_ex.id);
                        ctx.save()?;
                        // Single-screen view: replace the passed exercise with
                        // a short banner + the next exercise only.
                        if interactive_tty {
                            print!("\x1b[2J\x1b[H");
                        } else {
                            println!();
                        }
                        println!(
                            " {}",
                            watch_paint(
                                style,
                                "1;32",
                                &format!("✓ Exercise {} 통과", ex.id)
                            )
                        );
                        print_lines(&build_watch_lines(
                            &ctx.exercises,
                            &next_ex,
                            &ctx.progress,
                            None,
                            Some("저장하면 자동으로 채점됩니다."),
                            ctx.width,
                            style,
                        ));
                        io::stdout().flush().ok();
                        ex = next_ex;
                        // Wait for an edit before grading the new exercise.
                        grade_now = false;
                        continue;
                    }
                    None => {
                        let passed = ctx
                            .exercises
                            .iter()
                            .filter(|e| ctx.progress.get(&e.id).status == Status::Passed)
                            .count();
                        if interactive_tty {
                            print!("\x1b[2J\x1b[H");
                        } else {
                            println!();
                        }
                        println!(
                            " {}",
                            watch_paint(
                                style,
                                "1;32",
                                &format!("✓ Exercise {} 통과", ex.id)
                            )
                        );
                        println!(
                            " 모든 문제를 통과했습니다 ({}/{}).",
                            passed,
                            ctx.exercises.len()
                        );
                        return Ok(());
                    }
                }
            }
        }
        // Poll until the file changes. Ignore transient missing files while an
        // editor performs an atomic save.
        loop {
            std::thread::sleep(Duration::from_millis(300));
            let current = file_hash(&ex.source_path());
            if current.is_some() && current != last_hash {
                // Give editors a moment to finish writing.
                std::thread::sleep(Duration::from_millis(80));
                break;
            }
        }
        grade_now = true;
    }
}

fn print_help() {
    println!(
        r#"Tokio Exercises - Tokio/async Rust 실습 CLI

사용법:
  cargo run                      대화형 학습 모드 (TTY: TUI, 비TTY: 줄 단위 모드)
  cargo run -- list              전체 챕터/문제와 진행 상태
  cargo run -- status            전체 및 챕터별 진행도
  cargo run -- next              다음 미해결 문제로 이동
  cargo run -- prev              이전 미해결 문제로 이동
  cargo run -- goto 042          특정 문제로 이동 (통과한 문제 복습 포함)
  cargo run -- run 001           특정 문제의 테스트를 출력과 함께 실행 (채점 아님)
  cargo run -- check 001         특정 문제 자동 채점
  cargo run -- check-all         전체 문제 재채점
  cargo run -- hint [번호] [단계]  단계별 힌트 공개 (예: hint 12, hint 12 2, hint current 2)
  cargo run -- watch [001]       파일 변경 감시 + 자동 채점, 통과 시 다음 문제로 자동 이동
  cargo run -- reset 001         특정 문제를 최초 상태로 복원 (자동 백업)
  cargo run -- reset --all       전체 문제 복원 (전체 자동 백업)
  cargo run -- skip [001]        문제를 건너뜀 처리
  cargo run -- unskip [001]      건너뜀 해제
  cargo run -- solution 001      Reference Solution 확인 (명시적 요청)
  cargo run -- edit [001]        $VISUAL/$EDITOR로 문제 파일 열기
  cargo run -- lesson [챕터|번호] 챕터 레슨(Markdown) 출력
  cargo run -- sync              git progress 브랜치와 진행도 동기화 (최신 쪽 반영)
  cargo run -- sync --push       로컬 진행도/소스를 progress 브랜치에 저장
  cargo run -- sync --pull       원격 progress 브랜치에서 진행도/소스 복원
  cargo run -- sync --enable-auto 이 작업 복사본에서 자동 push/pull 활성화 (로컬 전용 설정)
  cargo run -- verify [번호...]   개발자용: 초기 상태/정답/오답/반복 실행 검증
  cargo run -- help              이 도움말

문제 번호는 `1`, `001` 모두 허용됩니다. 번호를 생략하면 현재 문제를 사용합니다.
진행도는 `.tokio-exercises/progress.json`에 저장됩니다.
"#
    );
}

fn dispatch(ctx: &mut Ctx, tokens: &[&str]) -> Result<Option<i32>, String> {
    let Some(cmd) = tokens.first().copied() else {
        return Ok(None);
    };
    let arg1 = tokens.get(1).copied();
    match cmd {
        "list" | "l" => cmd_list(ctx),
        "status" => cmd_status(ctx),
        "next" | "n" => do_next(ctx, true)?,
        "prev" | "p" => do_next(ctx, false)?,
        "run" | "r" => {
            let ok = run_and_show(ctx, arg1, "RUN")?;
            return Ok(Some(if ok { 0 } else { 1 }));
        }
        "check" | "c" => {
            let ok = run_and_show(ctx, arg1, "CHECK")?;
            return Ok(Some(if ok { 0 } else { 1 }));
        }
        "hint" | "h" => hint_from_tokens(ctx, &tokens[1..])?,
        "skip" | "s" => do_skip(ctx, arg1, true)?,
        "unskip" => do_skip(ctx, arg1, false)?,
        "edit" | "e" => do_edit(ctx, arg1)?,
        "solution" => do_solution(ctx, arg1)?,
        "goto" => do_goto(ctx, arg1)?,
        "reset" => do_reset(ctx, arg1, tokens.iter().any(|t| *t == "--all"))?,
        "lesson" => do_lesson(ctx, arg1)?,
        "help" | "?" => print_help(),
        _ => {
            return Err(format!(
                "알 수 없는 명령입니다: {cmd}. `help`를 확인하세요."
            ))
        }
    }
    Ok(None)
}

fn line_mode(ctx: &mut Ctx) -> Result<i32, String> {
    print_lines(&build_exercise_lines(
        &ctx.exercises,
        &ctx.exercises[ctx.current_index()].clone(),
        &ctx.progress,
        None,
        Some("비대화형(line) 모드입니다. 명령: r run, c check, h hint, n next, l list, s skip, e edit, reset, q quit"),
        ctx.width,
    ));
    let stdin = io::stdin();
    let mut exit_code = 0;
    loop {
        print!("tokio-exercises> ");
        io::stdout().flush().ok();
        let mut line = String::new();
        let n = stdin.read_line(&mut line).map_err(|e| e.to_string())?;
        if n == 0 {
            break;
        }
        let tokens: Vec<&str> = line.split_whitespace().collect();
        if tokens.is_empty() {
            continue;
        }
        match tokens[0] {
            "q" | "quit" | "exit" => break,
            "c" | "check" => {
                let arg = tokens.get(1).copied();
                if run_and_show(ctx, arg, "CHECK")? {
                    exit_code = 0;
                }
            }
            "r" | "run" => {
                let arg = tokens.get(1).copied();
                let _ = run_and_show(ctx, arg, "RUN")?;
            }
            "h" | "hint" => hint_from_tokens(ctx, &tokens[1..])?,
            "n" | "next" => do_next(ctx, true)?,
            "p" | "prev" => do_next(ctx, false)?,
            "l" | "list" => cmd_list(ctx),
            "s" | "skip" => do_skip(ctx, tokens.get(1).copied(), true)?,
            "e" | "edit" => do_edit(ctx, tokens.get(1).copied())?,
            "reset" => do_reset(
                ctx,
                tokens.get(1).copied().filter(|t| *t != "--all"),
                tokens.iter().any(|t| *t == "--all"),
            )?,
            "status" => cmd_status(ctx),
            "solution" => do_solution(ctx, tokens.get(1).copied())?,
            "help" | "?" => print_help(),
            _ => {
                let _ = dispatch(ctx, &tokens)?;
            }
        }
    }
    Ok(exit_code)
}

fn refresh_current(ctx: &mut Ctx) {
    if ensure_current(&ctx.exercises, &mut ctx.progress) {
        let _ = ctx.save();
    }
}

pub fn run() -> i32 {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let first = args.first().map(String::as_str);

    if matches!(first, Some("help") | Some("--help") | Some("-h")) {
        print_help();
        return 0;
    }
    if matches!(first, Some("version") | Some("--version") | Some("-V")) {
        println!("tokio-exercises {}", env!("CARGO_PKG_VERSION"));
        return 0;
    }

    if first == Some("verify") {
        let filters: Vec<String> = args[1..].to_vec();
        return match verify::run(&filters) {
            Ok(code) => code,
            Err(err) => {
                eprintln!("검증 오류: {err}");
                2
            }
        };
    }

    if first == Some("sync") {
        let quiet = args.iter().any(|a| a == "--quiet");
        let mode = if args.iter().any(|a| a == "--auto-push") {
            SyncMode::AutoPush
        } else if args.iter().any(|a| a == "--push") {
            SyncMode::Push
        } else if args.iter().any(|a| a == "--pull") {
            SyncMode::Pull
        } else {
            SyncMode::Auto
        };
        let root = match find_root() {
            Ok(root) => root,
            Err(err) => {
                if !quiet {
                    eprintln!("오류: {err}");
                }
                return 2;
            }
        };
        if args.iter().any(|a| a == "--enable-auto") {
            return match sync::enable_auto(&root) {
                Ok(msg) => {
                    if !quiet {
                        println!("{msg}");
                    }
                    0
                }
                Err(err) => {
                    if !quiet {
                        eprintln!("동기화 오류: {err}");
                    }
                    2
                }
            };
        }
        return match sync::run_sync(&root, mode) {
            Ok(msg) => {
                if !quiet {
                    if !msg.is_empty() {
                        println!("{msg}");
                    }
                    if !sync::auto_enabled(&root) {
                        println!("팁: 이 clone에서 진행도 자동 저장/복원을 켜려면 `cargo run -- sync --enable-auto`를 실행하세요.");
                    }
                }
                0
            }
            Err(err) => {
                if !quiet {
                    eprintln!("동기화 오류: {err}");
                }
                2
            }
        };
    }

    // Starting watch / interactive mode restores newer remote progress first.
    if args.is_empty() || first == Some("watch") {
        if let Ok(root) = find_root() {
            sync::auto_pull_on_start(&root);
        }
    }

    let mut ctx = match load_ctx(true) {
        Ok(ctx) => ctx,
        Err(err) => {
            eprintln!("오류: {err}");
            return 2;
        }
    };
    refresh_current(&mut ctx);

    if args.is_empty() {
        let stdin_tty = io::stdin().is_terminal();
        let stdout_tty = io::stdout().is_terminal();
        let result = if stdin_tty && stdout_tty {
            crate::tui::run_tui(&mut ctx)
        } else {
            line_mode(&mut ctx)
        };
        return match result {
            Ok(code) => code,
            Err(err) => {
                eprintln!("오류: {err}");
                2
            }
        };
    }

    let token_refs: Vec<&str> = args.iter().map(String::as_str).collect();
    let cmd = token_refs[0];
    let arg1 = token_refs.get(1).copied();

    let result: Result<i32, String> = (|| match cmd {
        "list" => {
            cmd_list(&ctx);
            Ok(0)
        }
        "status" => {
            cmd_status(&ctx);
            Ok(0)
        }
        "next" => {
            do_next(&mut ctx, true)?;
            Ok(0)
        }
        "prev" => {
            do_next(&mut ctx, false)?;
            Ok(0)
        }
        "run" => {
            let ok = run_and_show(&mut ctx, arg1, "RUN")?;
            Ok(if ok { 0 } else { 1 })
        }
        "check" => {
            let ok = run_and_show(&mut ctx, arg1, "CHECK")?;
            Ok(if ok { 0 } else { 1 })
        }
        "check-all" => {
            cmd_check_all(&mut ctx)?;
            Ok(0)
        }
        "hint" => {
            hint_from_tokens(&mut ctx, &token_refs[1..])?;
            Ok(0)
        }
        "watch" => {
            cmd_watch(&mut ctx, arg1)?;
            Ok(0)
        }
        "reset" => {
            let all = token_refs.iter().any(|t| *t == "--all");
            let id = arg1.filter(|a| *a != "--all");
            do_reset(&mut ctx, id, all)?;
            Ok(0)
        }
        "skip" => {
            do_skip(&mut ctx, arg1, true)?;
            Ok(0)
        }
        "unskip" => {
            do_skip(&mut ctx, arg1, false)?;
            Ok(0)
        }
        "solution" => {
            do_solution(&mut ctx, arg1)?;
            Ok(0)
        }
        "goto" => {
            do_goto(&mut ctx, arg1)?;
            Ok(0)
        }
        "edit" => {
            do_edit(&mut ctx, arg1)?;
            Ok(0)
        }
        "lesson" => {
            do_lesson(&mut ctx, arg1)?;
            Ok(0)
        }
        other => Err(format!(
            "알 수 없는 명령입니다: {other}. `cargo run -- help`를 확인하세요."
        )),
    })();

    match result {
        Ok(code) => code,
        Err(err) => {
            eprintln!("오류: {err}");
            2
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn normalize_variants() {
        assert_eq!(normalize_id("1"), Some("001".into()));
        assert_eq!(normalize_id("001"), Some("001".into()));
        assert_eq!(normalize_id("100"), Some("100".into()));
        assert_eq!(normalize_id("abc"), None);
        assert_eq!(normalize_id(""), None);
    }
}
