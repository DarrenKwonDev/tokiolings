//! Exercise 122 - String과 &str의 소유 경계
//!
//! 학습 목표
//! 빌린 입력에서 소유 String을 만들고, 소유 String을 소비해 재사용하고, 입력 일부를 빌린 &str을 반환하는 세 가지 함수를 구현한다.
//!
//! 요구사항
//! 1. normalize_symbol(raw: &str) -> String: 앞뒤 공백을 제거하고 ASCII 대문자로 바꾼 새 String을 반환하시오. 원본 raw는 빌리기만 한다.
//! 2. append_tag(text: String, tag: &str) -> String: 소유권을 받은 text 뒤에 '-'와 tag를 붙여 같은 String을 반환하시오. 새 String을 따로 만들지 말고 text를 재사용하시오.
//! 3. first_token(input: &str) -> &str: 첫 공백(' ') 앞까지의 부분을 input을 빌린 &str로 반환하시오. 공백이 없으면 전체, 빈 문자열이면 빈 문자열을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - first_token은 String을 새로 만들어 반환하지 마시오.

pub fn normalize_symbol(raw: &str) -> String {
    todo!()
}

pub fn append_tag(mut text: String, tag: &str) -> String {
    todo!()
}

pub fn first_token(input: &str) -> &str {
    todo!()
}
