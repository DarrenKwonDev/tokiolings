//! Exercise 027 - Arc::clone으로 워커마다 소유자 되기
//!
//! 학습 목표
//! Clone 불가능한 스케줄을 Arc로 공유하고, 워커를 spawn할 때마다 Arc::clone으로 소유자 핸들을 넘기며 원본은 마지막 정산에 사용한다.
//!
//! 요구사항
//! 1. fills를 workers개 워커에 겹치지 않게 나누어 처리하시오. worker 인덱스 i는 fills의 i, i+workers, ... 를 맡는다.
//! 2. 각 fill의 수수료는 fill * taker_bps / 10_000 - per_fill_fee 이며 정수 나눗셈(내림)이다.
//! 3. 각 워커는 맡은 fill 수수료의 합을 반환하고, 모든 워커 합에 원본 schedule의 base_fee를 더해 반환하시오.
//! 4. workers가 0이면 워커를 만들지 않고 base_fee만 반환하시오.
//! 5. spawn 후에도 원본 schedule을 사용해야 하므로 워커마다 Arc::clone(&schedule)을 넘기시오.
//!
//! 제약 조건
//! - 함수 시그니처와 FeeSchedule 정의를 변경하지 마시오.
//! - FeeSchedule에 Clone을 추가하거나 schedule 내부 값을 복제하지 마시오.

use std::sync::Arc;
use std::thread;

#[derive(Debug)]
pub struct FeeSchedule {
    pub taker_bps: i64,
    pub per_fill_fee: i64,
    pub base_fee: i64,
}

pub fn net_fees(schedule: Arc<FeeSchedule>, fills: Vec<i64>, workers: usize) -> i64 {
    todo!()
}
