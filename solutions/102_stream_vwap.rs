// Reference solution for Exercise 102 - Stream fold로 VWAP 계산
use futures_util::StreamExt;

pub async fn vwap(trades: Vec<(i64, u64)>) -> Option<f64> {
    let (notional, volume): (i128, u128) = futures_util::stream::iter(trades)
        .filter(|(_, qty)| futures_util::future::ready(*qty > 0))
        .fold((0i128, 0u128), |(notional, volume), (price, qty)| async move {
            (
                notional + price as i128 * qty as i128,
                volume + qty as u128,
            )
        })
        .await;
    if volume == 0 {
        None
    } else {
        Some(notional as f64 / volume as f64)
    }
}
