// Reference solution for Exercise 024 - JoinHandle
use tokio::task::JoinHandle;

pub async fn join_two_handles(a: JoinHandle<u32>, b: JoinHandle<u32>) -> (u32, u32) {
    let first = a.await.expect("first task panicked");
    let second = b.await.expect("second task panicked");
    (first, second)
}
