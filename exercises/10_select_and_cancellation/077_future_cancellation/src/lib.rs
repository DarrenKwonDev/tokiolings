//! Exercise 077 - Future Cancellation
//!
//! 학습 목표
//! Future를 await 중간에 drop하면 그 지점에서 취소되고 이후 코드가 실행되지 않는다는 것을 로그로 확인한다.
//!
//! 요구사항
//! 1. log에 "started"를 push하고 100ms sleep한 뒤 "finished"를 push하는 async 블록을 만드시오.
//! 2. 그 블록을 10ms timeout으로 감싸 취소하시오.
//! 3. 취소 후 log의 스냅샷을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - async 블록을 끝까지 await하지 마시오.

use std::sync::{Arc, Mutex};
use tokio::time::{sleep, Duration};

pub async fn cancel_unfinished(log: Arc<Mutex<Vec<&'static str>>>) -> Vec<&'static str> {
    todo!()
}
