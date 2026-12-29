//! Exercise 073 - Cancellation Safety
//!
//! 학습 목표
//! Tokio 주요 연산이 select!/timeout에서 취소되었을 때 안전한지 예측한다.
//!
//! 요구사항
//! 1. mpsc_recv: mpsc::Receiver::recv가 cancel safe인가?
//! 2. oneshot_receiver: oneshot Receiver를 select!에서 &mut로 기다리다 취소해도 안전한가?
//! 3. sleep: tokio::time::Sleep이 cancel safe인가?
//! 4. read_exact: AsyncReadExt::read_exact가 cancel safe인가?
//! 5. write_all: AsyncWriteExt::write_all이 cancel safe인가?
//! 6. 각 필드를 bool로 채워 반환하시오.
//!
//! 제약 조건
//! - answers 함수의 반환 타입과 필드 이름을 변경하지 마시오.

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CancellationSafetyAnswers {
    pub mpsc_recv: bool,
    pub oneshot_receiver: bool,
    pub sleep: bool,
    pub read_exact: bool,
    pub write_all: bool,
}

pub fn answers() -> CancellationSafetyAnswers {
    todo!()
}
