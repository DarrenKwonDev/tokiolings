//! Exercise 037 - async block의 캡처
//!
//! 학습 목표
//! async 블록이 &mut Vec<String>을 빌려 캡처하고, await 뒤에 변경 결과가 호출자 버퍼에 남는 것을 확인한다.
//!
//! 요구사항
//! 1. confirm_fill(fill_id).await 뒤에 buf에 fill_id를 push하는 async 블록을 만드시오.
//! 2. 블록은 buf.len()을 마지막 값으로 반환하시오.
//! 3. 그 async 블록을 await해 새 길이를 반환하고, 호출자의 buf에 fill_id가 추가되게 하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 confirm_fill 함수를 변경하지 마시오.
//! - buf를 복제(clone)하여 작업하지 마시오.

async fn confirm_fill(fill_id: &str) -> String {
    tokio::task::yield_now().await;
    fill_id.to_string()
}

pub async fn record_fill(log: &mut Vec<String>, fill_id: &str) -> usize {
    todo!()
}
