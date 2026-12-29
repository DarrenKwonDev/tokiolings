//! Exercise 028 - 태스크 내부 panic 처리
//!
//! 학습 목표
//! 태스크 안에서 발생한 panic이 호출자를 죽이지 않고 JoinError로 전달된다는 것을 확인한다.
//!
//! 요구사항
//! 1. should_panic이 true이면 태스크 안에서 panic하시오.
//! 2. 그렇지 않으면 7을 반환하는 태스크를 만드시오.
//! 3. JoinError를 사람이 읽을 수 있는 String으로 변환해 Err로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 호출자를 panic시켜서는 안 됩니다.

pub async fn run_maybe_panics(should_panic: bool) -> Result<u32, String> {
    todo!()
}
