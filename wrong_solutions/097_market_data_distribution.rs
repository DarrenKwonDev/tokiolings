// Representative WRONG solution for Exercise 097 - Market Data Distribution
// This file exists only for grader verification; it must fail the tests.
use std::time::Duration;
use tokio::sync::broadcast;
use tokio::time::sleep;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Quote {
    pub seq: u64,
    pub price: i64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SubscriberReport {
    pub subscriber_id: usize,
    pub received: usize,
    pub lagged_messages: u64,
    pub last_seq: Option<u64>,
    pub closed_cleanly: bool,
}

pub async fn distribute(
    quotes: Vec<Quote>,
    subscriber_count: usize,
    capacity: usize,
    publish_interval_ms: u64,
    slow_delay_ms: u64,
) -> Result<Vec<SubscriberReport>, String> {
    if subscriber_count == 0 {
        return Ok(Vec::new());
    }
    let capacity = capacity.max(1);
    let (tx, _initial_rx) = broadcast::channel::<Quote>(capacity);
    let mut handles = Vec::with_capacity(subscriber_count);
    for subscriber_id in 0..subscriber_count {
        let mut rx = tx.subscribe();
        handles.push(tokio::spawn(async move {
            let mut report = SubscriberReport {
                subscriber_id,
                received: 0,
                lagged_messages: 0,
                last_seq: None,
                closed_cleanly: false,
            };
            loop {
                match rx.recv().await {
                    Ok(quote) => {
                        report.received += 1;
                        report.last_seq = Some(quote.seq);
                        if subscriber_id > 0 && slow_delay_ms > 0 {
                            sleep(Duration::from_millis(slow_delay_ms)).await;
                        }
                    }
                    // Wrong: treats lag as fatal and abandons the subscription.
                    Err(broadcast::error::RecvError::Lagged(skipped)) => {
                        report.lagged_messages += skipped;
                        break;
                    }
                    Err(broadcast::error::RecvError::Closed) => {
                        report.closed_cleanly = true;
                        break;
                    }
                }
            }
            report
        }));
    }
    for quote in quotes {
        tx.send(quote).map_err(|e| format!("broadcast send failed: {e}"))?;
        if publish_interval_ms > 0 {
            sleep(Duration::from_millis(publish_interval_ms)).await;
        }
    }
    drop(tx);
    let mut reports = Vec::with_capacity(subscriber_count);
    for handle in handles {
        reports.push(handle.await.map_err(|e| format!("subscriber task failed: {e}"))?);
    }
    Ok(reports)
}
