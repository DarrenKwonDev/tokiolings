//! Exercise 039 - current_thread runtime
//!
//! 학습 목표
//! current_thread 런타임에서 spawn된 태스크들이 호출한 OS 스레드와 같은 ThreadId에서 실행된다는 것을 관찰한다.
//!
//! 요구사항
//! 1. current_thread 런타임을 만드시오.
//! 2. 그 런타임 안에서 태스크 3개를 spawn해 각 태스크가 실행된 OS 스레드의 ThreadId를 수집하시오.
//! 3. block_on을 호출한 스레드의 ThreadId와 세 태스크의 ThreadId 목록을 (호출자, 태스크들)로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - multi_thread 런타임을 사용하지 마시오.

use std::thread::ThreadId;

pub fn task_ids() -> (ThreadId, Vec<ThreadId>) {
    todo!()
}
