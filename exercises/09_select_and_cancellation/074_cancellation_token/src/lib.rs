//! Exercise 074 - CancellationToken
//!
//! 학습 목표
//! CancellationToken을 확인하며 작업을 반복하는 워커를 구현하고, 취소 시 협력적으로 루프를 빠져나오게 한다.
//!
//! 요구사항
//! 1. run_until_cancelled는 token.is_cancelled()가 true가 될 때까지 작업 수를 1씩 증가시키며 yield_now().await를 호출하시오.
//! 2. 루프를 빠져나오면 events에 "stopped"를 push하시오.
//! 3. 처리한 작업 수를 반환하시오.
//! 4. 이미 취소된 token이면 작업을 0개 처리하고 바로 "stopped"를 기록하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use std::sync::{Arc, Mutex};
use tokio_util::sync::CancellationToken;

pub async fn run_until_cancelled(
    token: CancellationToken,
    events: Arc<Mutex<Vec<String>>>,
) -> usize {
    todo!()
}
