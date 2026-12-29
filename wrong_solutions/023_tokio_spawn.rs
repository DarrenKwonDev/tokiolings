// Representative WRONG solution for Exercise 023 - tokio::spawn
// This file exists only for grader verification; it must fail the tests.
pub async fn spawn_double(value: u32) -> u32 {
    // Wrong operation, and no task is spawned.
    value + 2
}
