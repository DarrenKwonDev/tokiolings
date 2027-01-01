//! Exercise 023 - spawn 캡처와 'static 예측
//!
//! 학습 목표
//! 코드 조각을 읽고 thread::spawn 클로저가 컴파일되는지 예측한다. move가 참조를 소유로 바꾸지는 않는다는 것을 구분한다.
//!
//! 요구사항
//! 1. 스텁 주석의 6개 코드 조각이 각각 컴파일되면 true, 아니면 false로 SnippetAnswers를 채우시오.
//! 2. borrow_local: 지역 String을 move 없이 클로저가 빌린다.
//! 3. move_owned: 지역 String을 move로 옮긴다.
//! 4. move_ref_param: &str 매개변수를 move로 캡처한다.
//! 5. move_local_ref: 지역 String을 빌린 참조 변수를 move로 캡처한다.
//! 6. static_str: &'static str을 move로 캡처한다.
//! 7. scoped_borrow: thread::scope 안에서 지역 String을 빌린다.
//!
//! 제약 조건
//! - SnippetAnswers 필드와 answers 시그니처를 변경하지 마시오.
//! - 직접 컴파일해 보지 말고 클로저가 무엇을 캡처하는지 근거로 답하시오.

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SnippetAnswers {
    pub borrow_local: bool,
    pub move_owned: bool,
    pub move_ref_param: bool,
    pub move_local_ref: bool,
    pub static_str: bool,
    pub scoped_borrow: bool,
}

// 아래 코드 조각이 각각 컴파일되는지 예측해 answers()를 채워라.
//
// [borrow_local]
// fn borrow_local() {
//     let s = String::from("btc");
//     std::thread::spawn(|| println!("{s}"));
// }
//
// [move_owned]
// fn move_owned() {
//     let s = String::from("btc");
//     std::thread::spawn(move || println!("{s}"));
// }
//
// [move_ref_param]
// fn move_ref_param(s: &str) {
//     std::thread::spawn(move || println!("{s}"));
// }
//
// [move_local_ref]
// fn move_local_ref() {
//     let s = String::from("btc");
//     let r = &s;
//     std::thread::spawn(move || println!("{r}"));
// }
//
// [static_str]
// fn static_str() {
//     let s: &'static str = "btc";
//     std::thread::spawn(move || println!("{s}"));
// }
//
// [scoped_borrow]
// fn scoped_borrow() {
//     let s = String::from("btc");
//     std::thread::scope(|scope| {
//         scope.spawn(|| println!("{s}"));
//     });
// }
pub fn answers() -> SnippetAnswers {
    todo!()
}
