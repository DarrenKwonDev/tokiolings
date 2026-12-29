//! Exercise 061 - Request-Response
//!
//! 학습 목표
//! mpsc로 요청을 보내고 각 요청에 포함된 oneshot으로 응답을 받는 request-response 패턴을 구현한다.
//!
//! 요구사항
//! 1. capacity 4인 요청 채널을 만드시오.
//! 2. 서버 태스크는 Request를 받을 때마다 value의 제곱을 reply로 보내시오.
//! 3. ask는 각 요청을 보내고 대응하는 oneshot Receiver를 모아, 입력 순서대로 결과 Vec<i32>를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 Request 구조체를 변경하지 마시오.

use tokio::sync::{mpsc, oneshot};

pub struct Request {
    pub value: i32,
    pub reply: oneshot::Sender<i32>,
}

pub async fn ask(requests: Vec<i32>) -> Result<Vec<i32>, &'static str> {
    todo!()
}
