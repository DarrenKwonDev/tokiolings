//! Exercise 025 - 태스크 반환값
//!
//! 학습 목표
//! 태스크가 소유한 원본 심볼 문자열을 정규화해 반환하고, 호출자가 그 결과를 받는다.
//!
//! 요구사항
//! 1. raw를 소유한 태스크를 spawn하시오.
//! 2. 태스크 안에서 raw의 앞뒤 공백을 제거하고 대문자로 변환하시오.
//! 3. 호출자는 태스크의 반환값을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

pub async fn normalize_symbol(raw: String) -> String {
    tokio::spawn(async move { raw.trim().to_uppercase() })
        .await
        .unwrap()
}
