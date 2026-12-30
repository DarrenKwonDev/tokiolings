//! Exercise 005 - Arc와 공유 소유권
//!
//! 학습 목표
//! 읽기 전용 주문 배치를 Arc로 공유해 여러 스레드가 whitelist와 대조하고, 유효 주문 수를 병렬로 집계한다.
//!
//! 요구사항
//! 1. OrderBatch를 Arc로 감싸고 thread_count개의 스레드에 Arc::clone을 넘기시오.
//! 2. 각 스레드는 orders를 겹치지 않게 나누어 맡아, whitelist에 포함된 주문 수를 반환하시오.
//! 3. 각 스레드의 반환값을 합산해 전체 유효 주문 수를 반환하시오. thread_count가 0이면 0을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - OrderBatch나 내부 Vec<String>을 스레드마다 복제하지 마시오.

use std::{sync::Arc, thread};

/// 읽기 전용 주문 검증 배치. 여러 워커가 같은 인스턴스를 공유해서 읽는다.
pub struct OrderBatch {
    pub whitelist: Vec<String>,
    pub orders: Vec<String>,
}

pub fn count_valid_orders(batch: OrderBatch, thread_count: usize) -> usize {
    let shared = Arc::new(batch);
    let mut handles = Vec::with_capacity(thread_count);

    for i in 0..thread_count {
        let batch = Arc::clone(&shared);
        let handle = thread::spawn(move || {
            batch
                .orders
                .iter()
                .skip(i)
                .step_by(thread_count)
                .filter(|o| batch.whitelist.contains(*o))
                .count()
        });
        handles.push(handle);
    }

    handles
        .into_iter()
        .map(|h| h.join().expect("panic"))
        .sum::<usize>();

    todo!()
}
