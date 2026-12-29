use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::path::PathBuf;

#[derive(Debug, Clone, Deserialize)]
pub struct DocLink {
    pub title: String,
    pub url: String,
}

#[derive(Debug, Clone, Deserialize)]
pub struct AfterSolution {
    pub learned: String,
    pub why: String,
    pub compiler: String,
    pub runtime: String,
    pub mistakes: Vec<String>,
    pub real_world: String,
}

#[derive(Debug, Clone, Deserialize)]
pub struct Exercise {
    pub id: String,
    pub slug: String,
    pub title: String,
    pub chapter: String,
    pub chapter_title: String,
    pub chapter_dir: String,
    pub difficulty: String,
    pub kind: String,
    pub time_minutes: u32,
    pub objective: String,
    pub theory: String,
    pub apis: Vec<String>,
    pub requirements: Vec<String>,
    pub constraints: Vec<String>,
    #[serde(default)]
    pub manual_review: Vec<String>,
    pub tests: Vec<String>,
    pub hints: Vec<String>,
    pub after_solution: AfterSolution,
    #[serde(default)]
    pub docs: Vec<DocLink>,

    #[serde(skip)]
    pub dir: PathBuf,
}

impl Exercise {
    pub fn finish(&mut self, dir: PathBuf) {
        self.dir = dir;
    }

    pub fn package(&self) -> String {
        format!("tokio-exercises-{}", self.id)
    }

    pub fn source_rel(&self) -> String {
        format!(
            "exercises/{}/{}_{}/src/lib.rs",
            self.chapter_dir, self.id, self.slug
        )
    }

    pub fn source_path(&self) -> PathBuf {
        self.dir.join("src/lib.rs")
    }

    pub fn test_path(&self) -> PathBuf {
        self.dir.join("tests/grade.rs")
    }

    pub fn stem(&self) -> String {
        format!("{}_{}", self.id, self.slug)
    }

    pub fn template_source(&self, root: &std::path::Path) -> PathBuf {
        root.join("templates").join(format!("{}.rs", self.stem()))
    }

    pub fn template_test(&self, root: &std::path::Path) -> PathBuf {
        root.join("templates/tests")
            .join(format!("{}.rs", self.stem()))
    }

    pub fn solution_path(&self, root: &std::path::Path) -> PathBuf {
        root.join("solutions").join(format!("{}.rs", self.stem()))
    }

    pub fn wrong_solution_path(&self, root: &std::path::Path) -> PathBuf {
        root.join("wrong_solutions")
            .join(format!("{}.rs", self.stem()))
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize, Default)]
#[serde(rename_all = "snake_case")]
pub enum Status {
    #[default]
    NotStarted,
    InProgress,
    Passed,
    NeedsReview,
    Skipped,
}

impl Status {
    pub fn label(self) -> &'static str {
        match self {
            Status::NotStarted => "Not Started",
            Status::InProgress => "In Progress",
            Status::Passed => "Passed",
            Status::NeedsReview => "Needs Review",
            Status::Skipped => "Skipped",
        }
    }

    pub fn korean(self) -> &'static str {
        match self {
            Status::NotStarted => "시작 전",
            Status::InProgress => "진행 중",
            Status::Passed => "통과",
            Status::NeedsReview => "재검토 필요",
            Status::Skipped => "건너뜀",
        }
    }

    pub fn mark(self) -> &'static str {
        match self {
            Status::NotStarted => "[ ]",
            Status::InProgress => "[>]",
            Status::Passed => "[x]",
            Status::NeedsReview => "[~]",
            Status::Skipped => "[-]",
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct TestRecord {
    pub name: String,
    pub passed: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ExerciseProgress {
    #[serde(default)]
    pub status: Status,
    #[serde(default)]
    pub attempts: u32,
    #[serde(default)]
    pub hints_used: Vec<u32>,
    #[serde(default)]
    pub last_tests: Vec<TestRecord>,
    #[serde(default)]
    pub last_result: Option<String>,
    #[serde(default)]
    pub source_hash: Option<String>,
    #[serde(default)]
    pub updated_at: Option<u64>,
    #[serde(default)]
    pub solution_viewed: bool,
    #[serde(default)]
    pub completed_at: Option<u64>,
}

impl Default for ExerciseProgress {
    fn default() -> Self {
        Self {
            status: Status::NotStarted,
            attempts: 0,
            hints_used: Vec::new(),
            last_tests: Vec::new(),
            last_result: None,
            source_hash: None,
            updated_at: None,
            solution_viewed: false,
            completed_at: None,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct Progress {
    #[serde(default)]
    pub current: Option<String>,
    #[serde(default)]
    pub exercises: BTreeMap<String, ExerciseProgress>,
    /// Unix milliseconds of the last local save. Used to decide which side is
    /// newer when syncing progress through the git `progress` branch.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub saved_at_ms: Option<u64>,
}

impl Progress {
    pub fn get(&self, id: &str) -> ExerciseProgress {
        self.exercises.get(id).cloned().unwrap_or_default()
    }

    pub fn entry(&mut self, id: &str) -> &mut ExerciseProgress {
        self.exercises.entry(id.to_string()).or_default()
    }
}

#[derive(Debug, Clone, Default)]
pub struct OutputBlock {
    pub title: String,
    pub text: String,
}

#[derive(Debug, Clone)]
pub struct ChapterInfo {
    pub number: String,
    pub title: String,
    pub dir: String,
    pub exercise_ids: Vec<String>,
}
