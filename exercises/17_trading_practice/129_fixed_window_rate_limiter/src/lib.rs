//! Exercise 129 - WebSocket 고정 윈도우 레이트리밋
//!
//! 학습 목표
//! 초당·분당 한도를 가진 고정 윈도우 레이트리미터를 구현한다. 한도에 걸리면 다음 윈도우까지 남은 정확한 대기 시간을 반환한다.
//!
//! 요구사항
//! 1. new(per_second, per_minute)는 두 값이 0이면 panic(assert)하고, 초기 카운터는 비어 있는 상태로 시작하시오.
//! 2. for_websocket_messages()는 (5, 100), for_handshakes()는 (5, u32::MAX)로 만드시오.
//! 3. try_acquire_at(now)는 now.as_secs()가 새 초이면 초 사용량을, sec/60이 새 분이면 분 사용량을 0으로 리셋하시오.
//! 4. 초 사용량이 한도 이상이면 다음 초 경계까지 남은 시간 + 1ms를 Err로 반환하고, 분 사용량이 한도 이상이면 다음 분 경계까지 남은 시간 + 1ms를 Err로 반환하시오.
//! 5. 허용되면 초·분 사용량을 둘 다 1 증가시키고 Ok(())를 반환하시오.
//!
//! 제약 조건
//! - 구조체 필드와 함수 시그니처를 변경하지 마시오.
//! - 대기 시간을 계산할 때 saturating_sub를 사용해 now가 경계를 넘어도 panic하지 않게 하시오.

use std::time::Duration;

#[derive(Debug, Clone)]
pub struct FixedWindowLimiter {
    per_second: u32,
    per_minute: u32,
    sec_id: u64,
    sec_used: u32,
    min_id: u64,
    min_used: u32,
}

impl FixedWindowLimiter {
    pub fn new(per_second: u32, per_minute: u32) -> Self {
        todo!()
    }

    pub fn for_websocket_messages() -> Self {
        todo!()
    }

    pub fn for_handshakes() -> Self {
        todo!()
    }

    pub fn try_acquire_at(&mut self, now: Duration) -> Result<(), Duration> {
        todo!()
    }
}
