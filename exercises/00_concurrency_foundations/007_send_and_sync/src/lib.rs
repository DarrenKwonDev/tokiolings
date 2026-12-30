//! Exercise 007 - Send와 Sync
//!
//! 학습 목표
//! 대표적인 타입들의 Send/Sync 여부를 예측하고, auto trait가 스레드 안전성과 어떻게 연결되는지 이해한다.
//!
//! 요구사항
//! 1. Rc<i32>의 Send/Sync 여부를 채우시오.
//! 2. Cell<i32>의 Send/Sync 여부를 채우시오.
//! 3. Arc<Mutex<i32>>의 Send/Sync 여부를 채우시오.
//! 4. std::sync::MutexGuard<'_, i32>의 Send 여부를 채우시오.
//!
//! 제약 조건
//! - answers 함수의 반환 타입과 필드 이름을 변경하지 마시오.
//! - 실제로 타입을 스레드에 넘겨 보는 우회 대신 타입의 성질을 근거로 답하시오.

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SendSyncAnswers {
    pub rc_send: bool,
    pub rc_sync: bool,
    pub cell_send: bool,
    pub cell_sync: bool,
    pub arc_mutex_send: bool,
    pub arc_mutex_sync: bool,
    pub mutex_guard_send: bool,
}

pub fn answers() -> SendSyncAnswers {
    SendSyncAnswers {
        rc_send: false,
        rc_sync: false,
        cell_send: true,
        cell_sync: false,
        arc_mutex_send: true,
        arc_mutex_sync: true,
        mutex_guard_send: false,
    }
}
