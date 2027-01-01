//! Exercise 034 - 태스크 내부 panic 처리
//!
//! 학습 목표
//! 정산 태스크 안에서 발생한 panic이 호출자를 죽이지 않고 JoinError를 거쳐 Err로 보고되는 것을 확인한다.
//!
//! 요구사항
//! 1. settle_fill에서 lot_size가 0인지 태스크 안에서 assert로 검증하시오 (0이면 panic).
//! 2. 유효하면 fill_qty / lot_size를 태스크의 반환값으로 계산하시오.
//! 3. JoinError를 사람이 읽을 수 있는 String으로 변환해 Err로 반환하고, 호출자를 panic시키지 마시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 호출자를 panic시켜서는 안 됩니다.

pub async fn settle_fill(fill_qty: u64, lot_size: u64) -> Result<u64, String> {
    todo!()
}
