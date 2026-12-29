//! Exercise 040 - Send bound
//!
//! 학습 목표
//! std::sync::MutexGuard를 await 너머로 들고 갈 때 Future가 Send가 아니게 되는 문제를 임계 영역 축소로 해결한다.
//!
//! 요구사항
//! 1. 컴파일 오류를 수정하시오.
//! 2. MutexGuard를 await 너머로 유지하지 마시오.
//! 3. 카운터를 1 증가시킨 새 값을 태스크의 반환값으로 돌려주시오.
//!
//! 제약 조건
//! - 함수 시그니처와 반환 타입을 변경하지 마시오.

use std::sync::{Arc, Mutex};
use tokio::task::JoinHandle;

pub fn spawn_increment(counter: Arc<Mutex<i32>>) -> JoinHandle<i32> {
    tokio::spawn(async move {
        let mut guard = counter.lock().expect("mutex poisoned");
        tokio::task::yield_now().await;
        *guard += 1;
        *guard
    })
}
