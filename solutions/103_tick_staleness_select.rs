// Reference solution for Exercise 103 - select!로 시세 지연(stale) 감지
use std::time::Duration;
use tokio::sync::mpsc;

pub async fn next_tick_or_stale(
    rx: &mut mpsc::Receiver<i64>,
    max_gap: Duration,
) -> Result<i64, &'static str> {
    tokio::select! {
        tick = rx.recv() => tick.ok_or("closed"),
        _ = tokio::time::sleep(max_gap) => Err("stale"),
    }
}
