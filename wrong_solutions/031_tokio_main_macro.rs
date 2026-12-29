// Representative WRONG solution for Exercise 031 - #[tokio::main] 이해
// This file exists only for grader verification; it must fail the tests.
#[tokio::main]
pub async fn exercise() -> u32 {
    // Wrong value. The macro still creates a runtime, but the answer is 36.
    6 * 6
}
