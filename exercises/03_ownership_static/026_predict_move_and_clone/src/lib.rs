//! Exercise 026 - move 이후 사용과 Arc::clone 예측
//!
//! 학습 목표
//! move한 값을 나중에 다시 쓰는 코드, Arc를 clone해 각 스레드에 넘기는 코드가 컴파일되는지 예측한다.
//!
//! 요구사항
//! 1. 스텁 주석의 6개 코드 조각이 각각 컴파일되면 true, 아니면 false로 ArcAnswers를 채우시오.
//! 2. vec_moved_then_used: Vec을 move한 뒤 그 바인딩을 다시 읽는다.
//! 3. vec_cloned_before_move: Vec을 clone한 사본을 move한다.
//! 4. arc_moved_then_used: Arc 핸들을 move한 뒤 그 바인딩을 다시 쓴다.
//! 5. arc_cloned_before_move: Arc::clone으로 만든 핸들을 move한다.
//! 6. arc_borrowed_in_spawn: Arc를 move 없이 클로저가 빌린다.
//! 7. two_arc_clones_one_pointee: Arc::clone 두 개를 각각 다른 스레드로 move하고 원본도 계속 쓴다.
//!
//! 제약 조건
//! - ArcAnswers 필드와 answers 시그니처를 변경하지 마시오.
//! - 직접 컴파일해 보지 말고 move 이후 사용 가능 여부로 판단하시오.

use std::sync::Arc;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ArcAnswers {
    pub vec_moved_then_used: bool,
    pub vec_cloned_before_move: bool,
    pub arc_moved_then_used: bool,
    pub arc_cloned_before_move: bool,
    pub arc_borrowed_in_spawn: bool,
    pub two_arc_clones_one_pointee: bool,
}

// 아래 코드 조각이 각각 컴파일되는지 예측해 answers()를 채워라.
//
// [vec_moved_then_used]
// fn vec_moved_then_used() {
//     let v = vec![1, 2, 3];
//     std::thread::spawn(move || v.len());
//     println!("{}", v.len());
// }
//
// [vec_cloned_before_move]
// fn vec_cloned_before_move() {
//     let v = vec![1, 2, 3];
//     let owned = v.clone();
//     std::thread::spawn(move || owned.len());
//     println!("{}", v.len());
// }
//
// [arc_moved_then_used]
// fn arc_moved_then_used() {
//     let shared = Arc::new(vec![1, 2, 3]);
//     std::thread::spawn(move || shared.len());
//     println!("{}", shared.len());
// }
//
// [arc_cloned_before_move]
// fn arc_cloned_before_move() {
//     let shared = Arc::new(vec![1, 2, 3]);
//     let handle = Arc::clone(&shared);
//     std::thread::spawn(move || handle.len());
//     println!("{}", shared.len());
// }
//
// [arc_borrowed_in_spawn]
// fn arc_borrowed_in_spawn() {
//     let shared = Arc::new(vec![1, 2, 3]);
//     std::thread::spawn(|| shared.len());
//     println!("{}", shared.len());
// }
//
// [two_arc_clones_one_pointee]
// fn two_arc_clones_one_pointee() {
//     let shared = Arc::new(String::from("btc"));
//     let a = Arc::clone(&shared);
//     let b = Arc::clone(&shared);
//     let first = std::thread::spawn(move || a.len());
//     let second = std::thread::spawn(move || b.len());
//     let total = first.join().unwrap() + second.join().unwrap() + shared.len();
//     println!("{total}");
// }
pub fn answers() -> ArcAnswers {
    todo!()
}
