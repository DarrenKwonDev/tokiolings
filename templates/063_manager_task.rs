//! Exercise 063 - Manager Task
//!
//! 학습 목표
//! 상태를 소유한 manager 태스크가 Increment/Get 명령을 처리하고, 응답 실패에도 계속 동작하게 한다.
//!
//! 요구사항
//! 1. run_manager는 count=0에서 시작해 Increment { by, reply }마다 count += by 후 새 count를 reply로 보내시오.
//! 2. Get { reply }는 현재 count를 reply로 보내시오.
//! 3. reply.send 실패는 무시하고 계속 진행하시오.
//! 4. Receiver가 닫히면 최종 count를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 ManagerCommand enum을 변경하지 마시오.

use tokio::sync::{mpsc, oneshot};

pub enum ManagerCommand {
    Increment { by: i64, reply: oneshot::Sender<i64> },
    Get { reply: oneshot::Sender<i64> },
}

pub async fn run_manager(mut rx: mpsc::Receiver<ManagerCommand>) -> i64 {
    todo!()
}
