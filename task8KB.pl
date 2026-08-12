female(ryoshu).
female(valencina).
female(shiomi).
female(araya).
female(dias).

male(rien).
male(matthias).
male(callisto).
male(ricardo).

parent(ryoshu, araya).
parent(rien, ryoshu).
parent(shiomi, ryoshu).
parent(ricardo, matthias).
parent(dias, matthias).

sibling(rien, matthias).
sibling(rien, valencina).

mother(X, Y) :- parent(X, Y), female(X).
father(X, Y) :- parent(X, Y), male(X).

son(X, Y) :- parent(Y, X), male(X).
daughter(X, Y) :- parent(Y, X), female(X).

grandparent(X, Y) :- parent(X, Z), parent(Z, Y).
grandmother(X, Y) :- grandparent(X, Y), female(X).
grandfather(X, Y) :- grandparent(X, Y), male(X).