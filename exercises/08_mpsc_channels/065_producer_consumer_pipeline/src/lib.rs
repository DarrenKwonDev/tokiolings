//! Exercise 065 - Producer-Consumer 시스템
//!
//! 학습 목표
//! 두 단계 변환 파이프라인을 bounded mpsc 채널 두 개로 연결하고, 모든 Sender가 적시에 drop되어 정상 종료되게 한다.
//!
//! 요구사항
//! 1. capacity가 0이면 1로 간주하시오.
//! 2. producer는 items를 순서대로 첫 채널에 보내고 Sender를 drop하시오.
//! 3. stage1은 받은 v를 v*2로 변환해 둘째 채널로 보내고 Sender를 drop하시오.
//! 4. collector는 둘째 채널이 닫힐 때까지 결과를 모아 순서대로 반환하시오.
//! 5. 두 태스크의 panic을 await로 확인하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use tokio::sync::mpsc;

pub async fn transform_pipeline(items: Vec<u64>, capacity: usize) -> Vec<u64> {
    todo!()
}
