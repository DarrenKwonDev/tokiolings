//! Exercise 016 - await 기본 사용
//!
//! 학습 목표
//! async fn이 반환한 Future를 순서대로 await해 여러 계좌의 잔고를 조회한다.
//!
//! 요구사항
//! 1. accounts의 각 계좌에 대해 balance(account).await를 순서대로 호출하시오.
//! 2. 그 결과를 계좌 순서대로 Vec<i64>로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 balance 함수를 변경하지 마시오.

async fn balance(account: &str) -> i64 {
    match account {
        "alice" => 120,
        "bob" => 45,
        "carol" => 0,
        _ => -1,
    }
}

pub async fn load_balances(accounts: &[&str]) -> Vec<i64> {
    // bad impl
    let mut vec = Vec::with_capacity(4);
    for &acc in accounts {
        let b = balance(acc).await;
        vec.push(b);
    }
    vec
}
