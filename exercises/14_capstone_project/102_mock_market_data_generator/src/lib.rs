//! Exercise 102 - Mock Market Data Generator
//!
//! 학습 목표
//! seed 기반 LCG로 결정적인 MarketTick 시퀀스를 생성하고 가격/수량/spread 불변식을 지킨다.
//!
//! 요구사항
//! 1. state는 seed에서 시작해 각 호출마다 state = state * 6364136223846793005 + 1442695040888963407 (wrapping)로 갱신하시오.
//! 2. 초기 mid는 start_price.max(100)이고, 각 tick의 price는 mid + ((r1 % 5) as i64 - 2)를 100 이상으로 clamp한 값이시오.
//! 3. bid = price, spread = (r2 % 3) + 1, ask = bid + spread로 두시오.
//! 4. qty = ((r3 >> 32) % 1000) + 1로 두시오.
//! 5. seq는 0부터 count-1까지 증가시키시오.
//!
//! 제약 조건
//! - 함수 시그니처와 MarketTick 필드를 변경하지 마시오.
//! - 외부 난수 라이브러리나 시각을 사용하지 마시오.

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct MarketTick {
    pub seq: u64,
    pub price: i64,
    pub qty: u64,
    pub bid: i64,
    pub ask: i64,
}

pub fn generate_ticks(seed: u64, count: usize, start_price: i64) -> Vec<MarketTick> {
    let _ = (seed, count, start_price);
    todo!()
}

// ---- 아래는 문제 풀이를 돕기 위해 미리 채워 둔 보조 코드입니다 ----
fn next(state: &mut u64) -> u64 {
    *state = state
        .wrapping_mul(6_364_136_223_846_793_005)
        .wrapping_add(1_442_695_040_888_963_407);
    *state
}
