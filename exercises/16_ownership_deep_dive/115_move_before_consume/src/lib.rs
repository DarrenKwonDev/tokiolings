//! Exercise 115 - move 전에 필요한 값 확보하기
//!
//! 학습 목표
//!  Vec을 소유권째 소비하는 함수에 넘긴 뒤 원본을 다시 쓰려는 오류를, clone 없이 move 순서를 조정해 고친다.
//!
//! 요구사항
//! 1. summarize가 컴파일되도록 수정하시오.
//! 2. consume_sum 시그니처와 본문은 변경하지 마시오.
//! 3. data.clone()이나 새 Vec 생성을 하지 마시오.
//! 4. 반환 문자열은 정확히 "{label}: n={n} sum={total}" 형식이어야 하시오.
//!
//! 제약 조건
//! - summarize와 consume_sum의 시그니처를 변경하지 마시오.
//! - clone/new Vec으로 우회하지 마시오.

fn consume_sum(data: Vec<i64>) -> i64 {
    data.into_iter().sum()
}

pub fn summarize(data: Vec<i64>, label: &str) -> String {
    let total = consume_sum(data);
    format!("{label}: n={} sum={total}", data.len())
}
