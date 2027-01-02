//! Exercise 121 - Drop과 RAII 가드
//!
//! 학습 목표
//! Drop을 구현한 Guard가 스코프를 벗어날 때 이벤트를 기록하고 LIFO 순서로 해제되는 RAII 패턴을 구현한다.
//!
//! 요구사항
//! 1. Scope::enter(name)는 events에 "enter:{name}"을 push하고, name과 events를 소유한 Guard를 반환하시오.
//! 2. Guard가 drop될 때 events에 "drop:{name}"을 push하시오.
//! 3. Scope::events는 지금까지 기록된 이벤트를 clone한 Vec<String>으로 반환하시오.
//! 4. Guard가 살아 있는 동안에도 events를 읽을 수 있어야 하므로 RefCell borrow는 짧게 끝내시오.
//! 5. new_scope()와 기존 구조체 필드/시그니처는 변경하지 마시오.
//!
//! 제약 조건
//! - 함수 시그니처와 Scope/Guard의 필드 이름·타입을 변경하지 마시오.
//! - 이벤트 기록을 위해 전역 상태를 쓰지 마시오.

use std::cell::RefCell;
use std::rc::Rc;

pub struct Scope {
    events: Rc<RefCell<Vec<String>>>,
}

pub struct Guard {
    name: String,
    events: Rc<RefCell<Vec<String>>>,
}

pub fn new_scope() -> Scope {
    Scope {
        events: Rc::new(RefCell::new(Vec::new())),
    }
}

impl Scope {
    pub fn enter(&self, name: &str) -> Guard {
        todo!()
    }

    pub fn events(&self) -> Vec<String> {
        self.events.borrow().clone()
    }
}

impl Drop for Guard {
    fn drop(&mut self) {
        // Guard가 drop될 때 events에 "drop:{name}"을 push하도록 구현하시오.
        todo!()
    }
}
