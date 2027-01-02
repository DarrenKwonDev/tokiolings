//! Exercise 131 - 구독 세션 계획 분할
//!
//! 학습 목표
//! 마켓·데이터 타입·세션당 코드 예산이 주어졌을 때 결정적인 구독 세션 계획을 계산한다.
//!
//! 요구사항
//! 1. max_codes_per_session이 0이면 PlanError::ZeroLimit을 반환하시오.
//! 2. data_types를 정렬·중복 제거했을 때 비면 PlanError::EmptyDataTypes를 반환하시오.
//! 3. markets는 trim 후 ASCII 대문자로 바꾸고 빈 문자열을 버린 뒤 BTreeSet으로 정렬·중복 제거하시오. 남는 마켓이 없으면 PlanError::EmptyMarkets를 반환하시오.
//! 4. markets_per_session = (max_codes_per_session / data_types.len()).max(1)로 계산하고, 정렬된 마켓을 이 크기로 chunk 내어 index 0부터 SessionPlan을 만드시오.
//! 5. 각 SessionPlan은 data_types를 그대로 담고 index, markets를 채우며, total_codes()는 markets.len() * data_types.len()을 반환하시오.
//!
//! 제약 조건
//! - 구조체/에러 정의와 함수 시그니처를 변경하지 마시오.
//! - 입력 슬라이스를 변경하지 마시오.

use std::collections::BTreeSet;

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum DataType {
    Trade,
    Orderbook,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SessionPlan {
    pub index: usize,
    pub markets: Vec<String>,
    pub data_types: Vec<DataType>,
}

impl SessionPlan {
    pub fn total_codes(&self) -> usize {
        self.markets.len() * self.data_types.len()
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SubscriptionPlan {
    pub data_types: Vec<DataType>,
    pub max_codes_per_session: usize,
    pub sessions: Vec<SessionPlan>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum PlanError {
    EmptyMarkets,
    EmptyDataTypes,
    ZeroLimit,
}

pub fn build_plan(
    markets: &[String],
    data_types: &[DataType],
    max_codes_per_session: usize,
) -> Result<SubscriptionPlan, PlanError> {
    todo!()
}
