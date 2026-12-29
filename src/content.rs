use crate::model::{ChapterInfo, Exercise};
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};

/// Locate the project root.
///
/// Priority:
/// 1. `TOKIO_EXERCISES_ROOT`
/// 2. the current directory or one of its ancestors containing `tokio-exercises.toml`
/// 3. the source directory this binary was built from (handy for `cargo run`)
pub fn find_root() -> Result<PathBuf, String> {
    if let Ok(value) = std::env::var("TOKIO_EXERCISES_ROOT") {
        let path = PathBuf::from(&value);
        if is_root(&path) {
            return Ok(fs::canonicalize(&path).unwrap_or(path));
        }
        return Err(format!(
            "TOKIO_EXERCISES_ROOT={value:?} does not point at a tokio-exercises project"
        ));
    }

    if let Ok(cwd) = std::env::current_dir() {
        for dir in cwd.ancestors() {
            if is_root(dir) {
                return Ok(dir.to_path_buf());
            }
        }
    }

    let compiled = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    if is_root(&compiled) {
        return Ok(compiled);
    }

    Err("tokio-exercises 프로젝트 루트를 찾지 못했습니다. 프로젝트 안에서 실행하거나 TOKIO_EXERCISES_ROOT를 설정하세요.".to_string())
}

fn is_root(path: &Path) -> bool {
    path.join("tokio-exercises.toml").is_file() && path.join("exercises").is_dir()
}

pub fn load_exercises(root: &Path) -> Result<Vec<Exercise>, String> {
    let exercises_dir = root.join("exercises");
    let mut meta_paths = Vec::new();
    let chapters = fs::read_dir(&exercises_dir).map_err(|e| {
        format!(
            "{} 디렉터리를 읽지 못했습니다: {e}",
            exercises_dir.display()
        )
    })?;
    for chapter in chapters {
        let chapter = chapter.map_err(|e| e.to_string())?;
        if !chapter.file_type().map_err(|e| e.to_string())?.is_dir() {
            continue;
        }
        let entries = fs::read_dir(chapter.path()).map_err(|e| e.to_string())?;
        for entry in entries {
            let entry = entry.map_err(|e| e.to_string())?;
            if !entry.file_type().map_err(|e| e.to_string())?.is_dir() {
                continue;
            }
            let meta = entry.path().join("exercise.toml");
            if meta.is_file() {
                meta_paths.push(meta);
            }
        }
    }
    meta_paths.sort();

    let mut exercises = Vec::with_capacity(meta_paths.len());
    for meta_path in meta_paths {
        let text =
            fs::read_to_string(&meta_path).map_err(|e| format!("{}: {e}", meta_path.display()))?;
        let mut ex: Exercise =
            toml::from_str(&text).map_err(|e| format!("{} 파싱 실패: {e}", meta_path.display()))?;
        let dir = meta_path.parent().unwrap_or(&exercises_dir).to_path_buf();
        ex.finish(dir);
        exercises.push(ex);
    }
    exercises.sort_by(|a, b| a.id.cmp(&b.id));

    if exercises.is_empty() {
        return Err(
            "등록된 문제가 없습니다. `cargo run -- verify` 전에 콘텐츠를 생성하세요.".to_string(),
        );
    }

    for pair in exercises.windows(2) {
        if pair[0].id == pair[1].id {
            return Err(format!("중복된 문제 ID: {}", pair[0].id));
        }
    }

    Ok(exercises)
}

pub fn chapters(exercises: &[Exercise]) -> Vec<ChapterInfo> {
    let mut map: BTreeMap<String, ChapterInfo> = BTreeMap::new();
    for ex in exercises {
        let entry = map
            .entry(ex.chapter.clone())
            .or_insert_with(|| ChapterInfo {
                number: ex.chapter.clone(),
                title: ex.chapter_title.clone(),
                dir: ex.chapter_dir.clone(),
                exercise_ids: Vec::new(),
            });
        entry.exercise_ids.push(ex.id.clone());
    }
    map.into_values().collect()
}

/// Normalize "1", "001", " 1 " to "001".
pub fn normalize_id(input: &str) -> Option<String> {
    let trimmed = input.trim();
    if trimmed.is_empty() {
        return None;
    }
    let n: u32 = trimmed.parse().ok()?;
    Some(format!("{n:03}"))
}

pub fn find_exercise<'a>(exercises: &'a [Exercise], id: &str) -> Option<&'a Exercise> {
    let normalized = normalize_id(id)?;
    exercises.iter().find(|e| e.id == normalized)
}

pub fn fnv1a64(bytes: &[u8]) -> u64 {
    let mut hash: u64 = 0xcbf29ce484222325;
    for b in bytes {
        hash ^= *b as u64;
        hash = hash.wrapping_mul(0x100000001b3);
    }
    hash
}

pub fn file_hash(path: &Path) -> Option<String> {
    let bytes = fs::read(path).ok()?;
    Some(format!("{:016x}", fnv1a64(&bytes)))
}

/// Extract test names from `#[test]` / `#[tokio::test...]` functions.
/// Used by the verifier to confirm metadata and test sources agree.
pub fn test_function_names(source: &str) -> Vec<String> {
    let mut names = Vec::new();
    let mut pending_attr = false;
    for line in source.lines() {
        let trimmed = line.trim();
        if trimmed.starts_with("#[") {
            if trimmed.starts_with("#[test")
                || trimmed.starts_with("#[tokio::test")
                || trimmed.starts_with("#[tokio::test]")
            {
                pending_attr = true;
            }
            continue;
        }
        if trimmed.is_empty() || trimmed.starts_with("//") {
            continue;
        }
        if pending_attr && (trimmed.contains("fn ") || trimmed.starts_with("async fn ")) {
            let after = trimmed.split("fn ").nth(1).unwrap_or("").trim_start();
            let name: String = after
                .chars()
                .take_while(|c| c.is_ascii_alphanumeric() || *c == '_')
                .collect();
            if !name.is_empty() {
                names.push(name);
            }
        }
        pending_attr = false;
    }
    names
}
