// Representative WRONG solution for Exercise 103 - select!로 시세 지연(stale) 감지
// This file exists only for grader verification; it must fail the tests.
use std::time::Duration;
use tokio::sync::mpsc;

pub async fn next_tick_or_stale(
    rx: &mut mpsc::Receiver<i64>,
    max_gap: Duration,
) -> Result<i64, &'static str> {
    // Wrong: waits forever for a tick and never applies max_gap.
    let _ = max_gap;
    rx.recv().await.ok_or("closed")
}
