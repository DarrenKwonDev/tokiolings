//! Exercise 026 - JoinHandle drop과 detach
//!
//! 학습 목표
//! JoinHandle을 drop해도 태스크는 취소되지 않고 계속 실행된다는 것을 관찰한다.
//!
//! 요구사항
//! 1. release.notified().await 이후 log에 "done"을 push하는 태스크를 spawn하시오.
//! 2. 그 태스크의 JoinHandle을 await하지 말고 drop하시오.
//! 3. release.notify_one()으로 신호를 보내고 태스크가 로그를 기록할 기회를 준 뒤 로그 스냅샷을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - JoinHandle::abort를 호출하지 마시오.

use std::sync::{Arc, Mutex};
use tokio::sync::Notify;

pub async fn detach_and_release(log: Arc<Mutex<Vec<String>>>, release: Arc<Notify>) -> Vec<String> {
    let handle = tokio::spawn(async move {
        let _ = release.notified().await;
        log.lock().is_ok_and(|log| log.push("done"));
    });
    drop(handle);
}
