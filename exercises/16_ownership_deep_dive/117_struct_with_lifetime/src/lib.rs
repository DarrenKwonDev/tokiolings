//! Exercise 117 - 참조를 담는 구조체와 lifetime
//!
//! 학습 목표
//! 참조 필드를 가진 구조체와 impl에 lifetime 매개변수를 추가해, 원본 데이터를 소유하지 않는 뷰를 만든다.
//!
//! 요구사항
//! 1. BookView와 impl에 필요한 lifetime 매개변수를 추가해 컴파일되도록 하시오.
//! 2. best_bid는 bids의 최댓값을 반환하고 bids가 비었으면 None을 반환하시오.
//! 3. describe는 best_bid가 있으면 "{title}: best bid {best}", 없으면 "{title}: empty book"을 반환하시오.
//! 4. title이나 bids를 새 String/Vec으로 복사하지 마시오.
//!
//! 제약 조건
//! - 함수 이름과 필드 타입(&str, &[i64])을 소유 타입으로 바꾸지 마시오.

pub struct BookView {
    pub title: &str,
    pub bids: &[i64],
}

impl BookView {
    pub fn best_bid(&self) -> Option<i64> {
        self.bids.iter().copied().max()
    }

    pub fn describe(&self) -> String {
        match self.best_bid() {
            Some(best) => format!("{}: best bid {best}", self.title),
            None => format!("{}: empty book", self.title),
        }
    }
}
