use crate::content::file_hash;
use crate::model::{Exercise, ExerciseProgress, Progress, Status, TestRecord};
use std::fs;
use std::path::Path;
use std::time::{SystemTime, UNIX_EPOCH};

pub fn now_secs() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_secs())
        .unwrap_or(0)
}

pub fn state_dir(root: &Path) -> std::path::PathBuf {
    root.join(".tokio-exercises")
}

pub fn progress_path(root: &Path) -> std::path::PathBuf {
    state_dir(root).join("progress.json")
}

/// Load progress. A corrupt state file is moved aside so that `check-all` can rebuild it.
pub fn load_progress(root: &Path) -> (Progress, Option<String>) {
    let path = progress_path(root);
    match fs::read_to_string(&path) {
        Ok(text) => match serde_json::from_str::<Progress>(&text) {
            Ok(progress) => (progress, None),
            Err(err) => {
                let backup = state_dir(root).join(format!("progress.corrupt-{}.json", now_secs()));
                let _ = fs::create_dir_all(state_dir(root));
                let _ = fs::rename(&path, &backup);
                (
                    Progress::default(),
                    Some(format!(
                        "진행도 파일이 손상되어 {} 로 옮겼습니다 ({err}). `check-all`로 통과 상태를 복구할 수 있습니다.",
                        backup.display()
                    )),
                )
            }
        },
        Err(err) if err.kind() == std::io::ErrorKind::NotFound => (Progress::default(), None),
        Err(err) => (
            Progress::default(),
            Some(format!("진행도 파일을 읽지 못했습니다: {err}")),
        ),
    }
}

pub fn now_millis() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_millis() as u64)
        .unwrap_or(0)
}

pub fn save_progress(root: &Path, progress: &Progress) -> Result<(), String> {
    let dir = state_dir(root);
    fs::create_dir_all(&dir).map_err(|e| format!("{} 생성 실패: {e}", dir.display()))?;
    let path = progress_path(root);
    let tmp = dir.join("progress.json.tmp");
    let mut snapshot = progress.clone();
    snapshot.saved_at_ms = Some(now_millis());
    let text = serde_json::to_string_pretty(&snapshot).map_err(|e| e.to_string())?;
    fs::write(&tmp, text).map_err(|e| format!("{} 쓰기 실패: {e}", tmp.display()))?;
    fs::rename(&tmp, &path).map_err(|e| format!("{} 교체 실패: {e}", path.display()))?;
    Ok(())
}

/// Save progress and (when git sync is configured) trigger a background push
/// of the progress snapshot to the git `progress` branch.
pub fn persist_progress(root: &Path, progress: &Progress) -> Result<(), String> {
    save_progress(root, progress)?;
    crate::sync::spawn_auto_push(root);
    Ok(())
}

/// Reflect source edits made after a pass. Returns true when anything changed.
pub fn sync_reviews(_root: &Path, exercises: &[Exercise], progress: &mut Progress) -> bool {
    let mut changed = false;
    for ex in exercises {
        let current = file_hash(&ex.source_path());
        if let Some(entry) = progress.exercises.get_mut(&ex.id) {
            match entry.status {
                Status::Passed => {
                    if entry.source_hash.as_deref() != current.as_deref() {
                        if entry.source_hash.is_some() {
                            entry.status = Status::NeedsReview;
                            entry.updated_at = Some(now_secs());
                            changed = true;
                        }
                    }
                }
                Status::NeedsReview => {
                    if entry.source_hash.is_some() && entry.source_hash == current {
                        entry.status = Status::Passed;
                        entry.updated_at = Some(now_secs());
                        changed = true;
                    }
                }
                _ => {}
            }
        }
    }
    changed
}

pub fn unresolved(status: Status) -> bool {
    !matches!(status, Status::Passed | Status::Skipped)
}

/// Pick the next (or previous) exercise that still needs work, wrapping around.
pub fn next_target(
    exercises: &[Exercise],
    progress: &Progress,
    after: Option<&str>,
    forward: bool,
) -> Option<String> {
    let n = exercises.len();
    if n == 0 {
        return None;
    }
    let current_idx = after.and_then(|id| exercises.iter().position(|e| e.id == id));
    let start = match (current_idx, forward) {
        (Some(idx), true) => (idx + 1) % n,
        (Some(idx), false) => (idx + n - 1) % n,
        (None, true) => 0,
        (None, false) => n - 1,
    };
    for step in 0..n {
        let idx = if forward {
            (start + step) % n
        } else {
            (start + n - (step % n)) % n
        };
        let ex = &exercises[idx];
        if unresolved(progress.get(&ex.id).status) {
            return Some(ex.id.clone());
        }
    }
    None
}

pub fn ensure_current(exercises: &[Exercise], progress: &mut Progress) -> bool {
    let valid = progress
        .current
        .as_deref()
        .and_then(|id| exercises.iter().find(|e| e.id == id))
        .is_some();
    if valid {
        return false;
    }
    let fallback = next_target(exercises, progress, None, true)
        .or_else(|| exercises.first().map(|e| e.id.clone()));
    progress.current = fallback;
    true
}

pub fn apply_check(
    progress: &mut Progress,
    ex: &Exercise,
    passed: bool,
    tests: Vec<TestRecord>,
    outcome: &str,
    current_hash: Option<String>,
) {
    let entry = progress.entry(&ex.id);
    entry.attempts = entry.attempts.saturating_add(1);
    entry.last_tests = tests;
    entry.last_result = Some(outcome.to_string());
    entry.updated_at = Some(now_secs());
    if passed {
        entry.status = Status::Passed;
        entry.source_hash = current_hash;
        if entry.completed_at.is_none() {
            entry.completed_at = Some(now_secs());
        }
    } else if entry.source_hash.is_some() {
        entry.status = Status::NeedsReview;
    } else if entry.status != Status::Skipped {
        entry.status = Status::InProgress;
    } else {
        // A skipped exercise that was attempted and failed becomes active again.
        entry.status = Status::InProgress;
    }
}

pub fn record_hint(progress: &mut Progress, id: &str, level: u32) {
    let entry = progress.entry(id);
    if !entry.hints_used.contains(&level) {
        entry.hints_used.push(level);
        entry.hints_used.sort_unstable();
    }
    if entry.status == Status::NotStarted {
        entry.status = Status::InProgress;
    }
    entry.updated_at = Some(now_secs());
}

pub fn mark_solution_viewed(progress: &mut Progress, id: &str) {
    let entry = progress.entry(id);
    entry.solution_viewed = true;
    entry.updated_at = Some(now_secs());
}

pub fn mark_skipped(progress: &mut Progress, id: &str, skipped: bool) {
    let entry = progress.entry(id);
    if skipped {
        entry.status = Status::Skipped;
    } else if let Some(hash) = entry.source_hash.clone() {
        let _ = hash;
        entry.status = Status::InProgress;
    } else {
        entry.status = Status::InProgress;
    }
    entry.updated_at = Some(now_secs());
}

pub fn reset_entry(progress: &mut Progress, id: &str) {
    progress
        .exercises
        .insert(id.to_string(), ExerciseProgress::default());
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::model::{Status, TestRecord};

    fn sample_exercises() -> Vec<Exercise> {
        ["001", "002", "003"]
            .iter()
            .map(|id| {
                let toml = format!(
                    r#"
id = "{id}"
slug = "s{id}"
title = "t{id}"
chapter = "00"
chapter_title = "c"
chapter_dir = "00_c"
difficulty = "Beginner"
kind = "Implementation"
time_minutes = 5
objective = "o"
theory = "t"
apis = []
requirements = []
constraints = []
tests = ["a"]
hints = ["h1", "h2", "h3"]
[after_solution]
learned = "l"
why = "w"
compiler = "c"
runtime = "r"
mistakes = []
real_world = "rw"
"#
                );
                let mut ex: Exercise = toml::from_str(&toml).unwrap();
                ex.finish(std::path::PathBuf::from("."));
                ex
            })
            .collect()
    }

    #[test]
    fn next_target_skips_passed_and_skipped() {
        let exercises = sample_exercises();
        let mut progress = Progress::default();
        progress.exercises.insert(
            "001".into(),
            ExerciseProgress {
                status: Status::Passed,
                ..Default::default()
            },
        );
        progress.exercises.insert(
            "002".into(),
            ExerciseProgress {
                status: Status::Skipped,
                ..Default::default()
            },
        );
        assert_eq!(
            next_target(&exercises, &progress, None, true),
            Some("003".into())
        );
        assert_eq!(
            next_target(&exercises, &progress, Some("001"), true),
            Some("003".into())
        );
        assert_eq!(
            next_target(&exercises, &progress, Some("003"), true),
            Some("003".into())
        );
        assert_eq!(
            next_target(&exercises, &progress, Some("001"), false),
            Some("003".into())
        );
    }

    #[test]
    fn next_target_returns_none_when_everything_done() {
        let exercises = sample_exercises();
        let mut progress = Progress::default();
        for ex in &exercises {
            progress.exercises.insert(
                ex.id.clone(),
                ExerciseProgress {
                    status: Status::Passed,
                    ..Default::default()
                },
            );
        }
        assert_eq!(next_target(&exercises, &progress, None, true), None);
    }

    #[test]
    fn passed_then_failed_needs_review() {
        let exercises = sample_exercises();
        let ex = &exercises[0];
        let mut progress = Progress::default();
        apply_check(
            &mut progress,
            ex,
            true,
            vec![TestRecord {
                name: "a".into(),
                passed: true,
            }],
            "passed",
            Some("hash".into()),
        );
        assert_eq!(progress.get("001").status, Status::Passed);
        assert_eq!(progress.get("001").attempts, 1);

        apply_check(&mut progress, ex, false, vec![], "failed", None);
        assert_eq!(progress.get("001").status, Status::NeedsReview);
        assert_eq!(progress.get("001").attempts, 2);
    }

    #[test]
    fn failed_first_attempt_is_in_progress() {
        let exercises = sample_exercises();
        let mut progress = Progress::default();
        apply_check(&mut progress, &exercises[0], false, vec![], "failed", None);
        assert_eq!(progress.get("001").status, Status::InProgress);
    }

    #[test]
    fn passing_records_first_completion_and_solution_view_is_tracked() {
        let exercises = sample_exercises();
        let ex = &exercises[0];
        let mut progress = Progress::default();
        apply_check(&mut progress, ex, true, vec![], "passed", Some("h".into()));
        assert!(progress.get("001").completed_at.is_some());
        let first_completed = progress.get("001").completed_at;

        apply_check(&mut progress, ex, true, vec![], "passed", Some("h2".into()));
        assert_eq!(progress.get("001").completed_at, first_completed);

        assert!(!progress.get("001").solution_viewed);
        mark_solution_viewed(&mut progress, "001");
        assert!(progress.get("001").solution_viewed);
        reset_entry(&mut progress, "001");
        assert!(!progress.get("001").solution_viewed);
        assert!(progress.get("001").completed_at.is_none());
    }

    #[test]
    fn skipped_then_passed_is_passed() {
        let exercises = sample_exercises();
        let mut progress = Progress::default();
        mark_skipped(&mut progress, "001", true);
        assert_eq!(progress.get("001").status, Status::Skipped);
        apply_check(
            &mut progress,
            &exercises[0],
            true,
            vec![],
            "passed",
            Some("h".into()),
        );
        assert_eq!(progress.get("001").status, Status::Passed);
    }
}
