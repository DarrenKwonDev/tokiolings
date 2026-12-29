//! Exercise 056 - 채널 종료와 Drop
//!
//! 학습 목표
//! 모든 Sender가 drop된 뒤 Receiver가 None을 받아 종료된다는 것을 확인한다.
//!
//! 요구사항
//! 1. capacity 2인 채널을 만드시오.
//! 2. 생산자 태스크에서 values를 순서대로 보내고 Sender를 drop하시오.
//! 3. Receiver가 None을 받을 때까지 모든 값을 수집하시오.
//! 4. (수집한 값들, None으로 정상 종료되었는지 여부)를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use tokio::sync::mpsc;

pub async fn collect_after_close(values: Vec<i32>) -> (Vec<i32>, bool) {
    todo!()
}
