// Reference solution for Exercise 101 - StreamExt로 큰 체결만 필터링
use futures_util::StreamExt;

pub async fn filter_large_trades(trades: Vec<(i64, u64)>, min_qty: u64) -> Vec<(i64, u64)> {
    futures_util::stream::iter(trades)
        .filter(|(_, qty)| futures_util::future::ready(*qty >= min_qty))
        .collect()
        .await
}
