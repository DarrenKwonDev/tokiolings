// Representative WRONG solution for Exercise 107 - Integration Quiz: 시세 수집 루프
// This file exists only for grader verification; it must fail the tests.
use std::time::Duration;
use tokio::sync::mpsc;

pub async fn collect_until_gap(
    rx: &mut mpsc::Receiver<i64>,
    max_gap: Duration,
    max_ticks: usize,
) -> (Vec<i64>, &'static str) {
    // Wrong: reports a stale feed as "closed".
    let mut ticks = Vec::with_capacity(max_ticks);
    while ticks.len() < max_ticks {
        tokio::select! {
            tick = rx.recv() => match tick {
                Some(price) => ticks.push(price),
                None => return (ticks, "closed"),
            },
            _ = tokio::time::sleep(max_gap) => return (ticks, "closed"),
        }
    }
    (ticks, "full")
}
