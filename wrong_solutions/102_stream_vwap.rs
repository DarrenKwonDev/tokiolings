// Representative WRONG solution for Exercise 102 - Stream fold로 VWAP 계산
// This file exists only for grader verification; it must fail the tests.
use futures_util::StreamExt;

pub async fn vwap(trades: Vec<(i64, u64)>) -> Option<f64> {
    // Wrong: plain arithmetic mean of prices, ignoring quantity weights.
    let prices: Vec<f64> = futures_util::stream::iter(trades)
        .filter(|(_, qty)| futures_util::future::ready(*qty > 0))
        .map(|(price, _)| price as f64)
        .collect()
        .await;
    if prices.is_empty() {
        None
    } else {
        Some(prices.iter().sum::<f64>() / prices.len() as f64)
    }
}
