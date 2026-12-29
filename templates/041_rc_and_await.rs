//! Exercise 041 - Rc와 await
//!
//! 학습 목표
//! Rc가 !Send이므로 tokio::spawn에 넘길 수 없다는 것을 이해하고, current_thread 컨텍스트에서 join!으로 안전하게 사용한다.
//!
//! 요구사항
//! 1. values를 Rc<Vec<u64>>로 감싸 두 async 블록에 Rc::clone으로 공유하시오.
//! 2. 두 블록의 합을 tokio::join!으로 실행해 더한 값을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - tokio::spawn을 사용하지 마시오.
//! - 입력 Vec을 복제하지 마시오.

use std::rc::Rc;

pub async fn local_rc_sum(values: Vec<u64>) -> u64 {
    todo!()
}
