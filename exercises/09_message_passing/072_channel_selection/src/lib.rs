//! Exercise 072 - Channel Selection
//!
//! 학습 목표
//! tokio::select!로 두 mpsc Receiver를 동시에 기다리며 어느 쪽이 닫혀도 나머지를 끝까지 소비한다.
//!
//! 요구사항
//! 1. capacity 4인 두 mpsc 채널 a, b를 만들고 각 입력 Vec을 보내는 생산자 태스크를 spawn하시오.
//! 2. select!로 두 Receiver를 모두 감시하되, A에서 받은 v는 v*10, B에서 받은 v는 v*100으로 변환해 결과 Vec에 넣으시오.
//! 3. 한 채널이 None으로 닫혀도 다른 채널은 계속 소비하고, 둘 다 닫히면 종료하시오.
//! 4. 생산자 태스크들을 await한 뒤 모은 결과를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 결과 순서는 보장하지 않는다(테스트가 정렬).

use tokio::sync::mpsc;

pub async fn select_merge(a: Vec<i32>, b: Vec<i32>) -> Vec<i32> {
    todo!()
}
