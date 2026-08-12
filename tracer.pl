% --------------------------------------------------
% Proof tracing meta-interpreter
% --------------------------------------------------

trace_query(Goal, Trace) :-
    prove(Goal, Trace).


% --------------------------------------------------
% Base facts
% --------------------------------------------------

prove(Goal, [fact(Goal)]) :-
    base_fact(Goal),
    call(Goal).


% --------------------------------------------------
% Rules
% --------------------------------------------------

prove(mother(X, Y), Trace) :-
    prove(parent(X, Y), T1),
    prove(female(X), T2),
    append(T1, T2, T),
    append(T, [derived(mother(X, Y))], Trace).


prove(father(X, Y), Trace) :-
    prove(parent(X, Y), T1),
    prove(male(X), T2),
    append(T1, T2, T),
    append(T, [derived(father(X, Y))], Trace).


prove(son(X, Y), Trace) :-
    prove(parent(Y, X), T1),
    prove(male(X), T2),
    append(T1, T2, T),
    append(T, [derived(son(X, Y))], Trace).


prove(daughter(X, Y), Trace) :-
    prove(parent(Y, X), T1),
    prove(female(X), T2),
    append(T1, T2, T),
    append(T, [derived(daughter(X, Y))], Trace).


prove(grandparent(X, Y), Trace) :-
    prove(parent(X, Z), T1),
    prove(parent(Z, Y), T2),
    append(T1, T2, T),
    append(T, [derived(grandparent(X, Y))], Trace).


prove(grandmother(X, Y), Trace) :-
    prove(grandparent(X, Y), T1),
    prove(female(X), T2),
    append(T1, T2, T),
    append(T, [derived(grandmother(X, Y))], Trace).


prove(grandfather(X, Y), Trace) :-
    prove(grandparent(X, Y), T1),
    prove(male(X), T2),
    append(T1, T2, T),
    append(T, [derived(grandfather(X, Y))], Trace).


% --------------------------------------------------
% Base predicate identification
% --------------------------------------------------

base_fact(female(_)).
base_fact(male(_)).
base_fact(parent(_, _)).
base_fact(sibling(_, _)).

% --------------------------------------------------
% Failure tracing
% --------------------------------------------------

trace_failure(Goal, Trace) :-
    failure_reason(Goal, Trace).

% --------------------------------------------------
% Mother
% --------------------------------------------------

failure_reason(mother(X, Y), Trace) :-
    (
        prove(parent(X, Y), ParentTrace)
        ->
        (
            prove(female(X), FemaleTrace)
            ->
            append(ParentTrace, FemaleTrace, T),
            append(T, [failed(mother(X, Y))], Trace)
            ;
            append(
                ParentTrace,
                [required(female(X)),
                 not_found(female(X)),
                 failed(mother(X, Y))],
                Trace
            )
        )
        ;
        Trace = [
            required(parent(X, Y)),
            not_found(parent(X, Y)),
            failed(mother(X, Y))
        ]
    ).

% --------------------------------------------------
% Father
% --------------------------------------------------

failure_reason(father(X, Y), Trace) :-
    (
        prove(parent(X, Y), ParentTrace)
        ->
        (
            prove(male(X), MaleTrace)
            ->
            append(ParentTrace, MaleTrace, T),
            append(T, [failed(father(X, Y))], Trace)
            ;
            append(
                ParentTrace,
                [required(male(X)),
                 not_found(male(X)),
                 failed(father(X, Y))],
                Trace
            )
        )
        ;
        Trace = [
            required(parent(X, Y)),
            not_found(parent(X, Y)),
            failed(father(X, Y))
        ]
    ).