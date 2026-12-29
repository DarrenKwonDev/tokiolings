//! Exercise 037 - async block의 캡처
//!
//! 학습 목표
//! async 블록이 &mut 참조를 빌려 캡처하고 await 후 변경 결과가 원본에 남는 것을 확인한다.
//!
//! 요구사항
//! 1. async 블록 안에서 buf.push(value)를 수행하고 buf.len()을 반환하시오.
//! 2. 그 async 블록을 await해 새 길이를 반환하시오.
//! 3. 호출자의 buf에 value가 실제로 추가되어야 하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - buf를 복제(clone)하여 작업하지 마시오.

pub async fn append_via_block(buf: &mut Vec<i32>, value: i32) -> usize {
    todo!()
}
