//! Exercise 038 - async move
//!
//! 학습 목표
//! async move로 캡처한 String의 소유권을 Future에 넘겨 'static Future를 만들고 tokio::spawn할 수 있게 한다.
//!
//! 요구사항
//! 1. text의 소유권을 가져가 대문자로 변환하는 Future를 반환하시오.
//! 2. 반환된 Future는 tokio::spawn에 넘길 수 있을 만큼 독립적('static)이어야 하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

pub fn into_future(text: String) -> impl std::future::Future<Output = String> {
    // Initial placeholder: owns the text but does not transform it (and does not use async).
    std::future::ready(text)
}
