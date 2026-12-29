// Reference solution for Exercise 107 - Integration Quiz: 시세 수집 루프
use std::time::Duration;
use tokio::sync::mpsc;

pub async fn collect_until_gap(
    rx: &mut mpsc::Receiver<i64>,
    max_gap: Duration,
    max_ticks: usize,
) -> (Vec<i64>, &'static str) {
    let mut ticks = Vec::with_capacity(max_ticks);
    while ticks.len() < max_ticks {
        tokio::select! {
            tick = rx.recv() => match tick {
                Some(price) => ticks.push(price),
                None => return (ticks, "closed"),
            },
            _ = tokio::time::sleep(max_gap) => return (ticks, "stale"),
        }
    }
    (ticks, "full")
}
