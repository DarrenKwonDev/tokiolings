//! Exercise 119 - iter 중 remove의 함정과 retain
//!
//! 학습 목표
//! iter() 순회 중 Vec::remove를 호출하는 코드의 차용 오류를, clone 없이 retain으로 제자리 필터링해 고친다.
//!
//! 요구사항
//! 1. remove_zeros가 컴파일되고 동작하도록 수정하시오.
//! 2. values에서 0인 원소를 모두 제거하고, 나머지 원소의 순서는 유지하시오.
//! 3. 제거한 원소의 개수를 반환하시오.
//! 4. 새 Vec을 만들거나 values.clone()을 하지 말고 제자리에서 처리하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - clone/new Vec/iterator collect로 우회하지 마시오.

pub fn remove_zeros(values: &mut Vec<i64>) -> usize {
    let before = values.len();
    for (i, value) in values.iter().enumerate() {
        if *value == 0 {
            values.remove(i);
        }
    }
    before - values.len()
}
