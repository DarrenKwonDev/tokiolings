//! Exercise 013 - Future와 소유권
//!
//! 학습 목표
//! async 블록이 값을 빌려 쓰는 Future를 만든 뒤, await 후에도 원래 소유자를 계속 사용할 수 있음을 확인한다.
//!
//! 요구사항
//! 1. async 블록 안에서 text의 바이트 길이를 계산해 usize를 내시오.
//! 2. 원본 text와 길이를 함께 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - String을 복제하지 마시오.
//! - 주어진 코드 구조를 유지하고 async 블록 안만 채우시오.

pub async fn measure_and_return(text: String) -> (String, usize) {
    let len: usize = async { (text, text.len()) }.await;
    (text, len)
}
