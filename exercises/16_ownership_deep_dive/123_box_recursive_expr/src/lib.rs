//! Exercise 123 - Box로 재귀 타입 소유하기
//!
//! 학습 목표
//! Box<Expr>로 자기 참조 재귀 enum을 정의하고, 참조로 빌려 재귀 평가·깊이 계산을 구현한다.
//!
//! 요구사항
//! 1. eval(expr: &Expr) -> i64: Num은 값을, Add는 두 자식의 합, Mul은 두 자식의 곱을 반환하시오.
//! 2. depth(expr: &Expr) -> usize: Num은 1, Add/Mul은 1 + max(왼쪽 깊이, 오른쪽 깊이)를 반환하시오.
//! 3. expr을 소유권째 소비하거나 clone하지 말고 참조로 재귀 호출하시오.
//!
//! 제약 조건
//! - Expr enum 정의와 함수 시그니처를 변경하지 마시오.
//! - eval/depth에서 expr.clone()이나 String/Vec 같은 우회 저장을 하지 마시오.

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Expr {
    Num(i64),
    Add(Box<Expr>, Box<Expr>),
    Mul(Box<Expr>, Box<Expr>),
}

pub fn eval(expr: &Expr) -> i64 {
    todo!()
}

pub fn depth(expr: &Expr) -> usize {
    todo!()
}
