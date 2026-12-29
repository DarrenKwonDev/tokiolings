// Representative WRONG solution for Exercise 024 - JoinHandle
// This file exists only for grader verification; it must fail the tests.
use tokio::task::JoinHandle;

pub async fn join_two_handles(a: JoinHandle<u32>, b: JoinHandle<u32>) -> (u32, u32) {
    // Wrong: never collects the second task's value, so b is detached.
    let first = a.await.unwrap();
    (first, 0)
}
