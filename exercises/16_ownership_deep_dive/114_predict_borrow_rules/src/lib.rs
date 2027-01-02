//! Exercise 114 - borrow 규칙 컴파일 예측
//!
//! 학습 목표
//! 코드 조각을 읽고 차용 충돌, NLL, local 참조 반환, use after move가 컴파일되는지 예측한다.
//!
//! 요구사항
//! 1. 스텁 주석의 6개 코드 조각이 각각 컴파일되면 true, 아니면 false로 BorrowAnswers를 채우시오.
//! 2. two_mut_refs: 같은 Vec에 가변 참조를 두 개 만든다.
//! 3. mutate_while_borrowed: 불변 참조가 살아 있는 동안 String을 변경한다.
//! 4. nll_after_last_use: 가변 참조의 마지막 사용 뒤에 원본을 다시 읽는다.
//! 5. return_local_ref: 지역 String을 빌린 &str을 'static 반환으로 돌려준다.
//! 6. use_after_move: String을 다른 변수로 옮긴 뒤 원래 변수를 읽는다.
//! 7. clone_keeps_both: String을 clone한 뒤 원본과 사본을 함께 읽는다.
//!
//! 제약 조건
//! - BorrowAnswers 필드와 answers 시그니처를 변경하지 마시오.
//! - 직접 컴파일해 보지 말고 차용 규칙으로 판단하시오.

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct BorrowAnswers {
    pub two_mut_refs: bool,
    pub mutate_while_borrowed: bool,
    pub nll_after_last_use: bool,
    pub return_local_ref: bool,
    pub use_after_move: bool,
    pub clone_keeps_both: bool,
}

// 아래 코드 조각이 각각 컴파일되는지 예측해 answers()를 채워라.
//
// [two_mut_refs]
// fn two_mut_refs() {
//     let mut v = vec![1, 2, 3];
//     let a = &mut v;
//     let b = &mut v;
//     a.push(4);
//     b.push(5);
// }
//
// [mutate_while_borrowed]
// fn mutate_while_borrowed() {
//     let mut s = String::from("btc");
//     let r = &s;
//     s.push_str("-usd");
//     println!("{r}");
// }
//
// [nll_after_last_use]
// fn nll_after_last_use() {
//     let mut s = String::from("btc");
//     let r = &mut s;
//     r.push_str("-usd");
//     let len = s.len();
//     println!("{len}");
// }
//
// [return_local_ref]
// fn return_local_ref() -> &'static str {
//     let s = String::from("btc");
//     s.as_str()
// }
//
// [use_after_move]
// fn use_after_move() {
//     let s = String::from("btc");
//     let moved = s;
//     println!("{s}");
// }
//
// [clone_keeps_both]
// fn clone_keeps_both() {
//     let s = String::from("btc");
//     let copy = s.clone();
//     println!("{s} {copy}");
// }
pub fn answers() -> BorrowAnswers {
    BorrowAnswers {
        two_mut_refs: false,
        mutate_while_borrowed: todo!(),
        nll_after_last_use: todo!(),
        return_local_ref: todo!(),
        use_after_move: todo!(),
        clone_keeps_both: todo!(),
    }
}
