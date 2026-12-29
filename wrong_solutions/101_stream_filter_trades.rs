// Representative WRONG solution for Exercise 101 - StreamExt로 큰 체결만 필터링
// This file exists only for grader verification; it must fail the tests.
use futures_util::StreamExt;

pub async fn filter_large_trades(trades: Vec<(i64, u64)>, min_qty: u64) -> Vec<(i64, u64)> {
    // Wrong: strict comparison drops trades exactly at min_qty.
    futures_util::stream::iter(trades)
        .filter(|(_, qty)| futures_util::future::ready(*qty > min_qty))
        .collect()
        .await
}
