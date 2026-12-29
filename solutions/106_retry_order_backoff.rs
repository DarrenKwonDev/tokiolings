// Reference solution for Exercise 106 - 지수 백오프 주문 재시도와 가상 시간 테스트
use std::time::Duration;

pub async fn retry_order(outcomes: &[bool], base_delay: Duration) -> Result<usize, &'static str> {
    if outcomes.is_empty() {
        return Err("exhausted");
    }
    for (i, ok) in outcomes.iter().enumerate() {
        if *ok {
            return Ok(i);
        }
        if i + 1 < outcomes.len() {
            tokio::time::sleep(base_delay * (1u32 << i)).await;
        }
    }
    Err("exhausted")
}
