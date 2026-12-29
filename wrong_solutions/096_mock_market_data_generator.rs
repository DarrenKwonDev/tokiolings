// Representative WRONG solution for Exercise 096 - Mock Market Data Generator
// This file exists only for grader verification; it must fail the tests.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct MarketTick {
    pub seq: u64,
    pub price: i64,
    pub qty: u64,
    pub bid: i64,
    pub ask: i64,
}

fn next(state: &mut u64) -> u64 {
    *state = state
        .wrapping_mul(6_364_136_223_846_793_005)
        .wrapping_add(1_442_695_040_888_963_407);
    *state
}

pub fn generate_ticks(seed: u64, count: usize, start_price: i64) -> Vec<MarketTick> {
    // Wrong: no floor at 100 and spread can exceed 3.
    let mut state = seed;
    let mut mid = start_price;
    let mut ticks = Vec::with_capacity(count);
    for seq in 0..count {
        let r1 = next(&mut state);
        mid += (r1 % 5) as i64 - 2;
        let r2 = next(&mut state);
        let spread = (r2 % 5) as i64 + 1;
        let r3 = next(&mut state);
        let qty = ((r3 >> 32) % 1000) + 1;
        ticks.push(MarketTick {
            seq: seq as u64,
            price: mid,
            qty,
            bid: mid,
            ask: mid + spread,
        });
    }
    ticks
}
