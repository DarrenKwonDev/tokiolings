// Representative WRONG solution for Exercise 039 - 'static bound
// This file exists only for grader verification; it must fail the tests.
use tokio::task::JoinHandle;

pub fn spawn_owned(text: &str) -> JoinHandle<String> {
    // Wrong: owns a copy, but lowercases it so the task output is changed.
    let owned = text.to_owned();
    tokio::spawn(async move { owned.to_lowercase() })
}
