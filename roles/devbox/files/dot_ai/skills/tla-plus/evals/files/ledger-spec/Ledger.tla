---- MODULE Ledger ----
EXTENDS Naturals, FiniteSets
CONSTANTS Accounts, Limit, Cap
VARIABLES balance, deposited
vars == <<balance, deposited>>

Sum(f) == LET RECURSIVE S(_)
              S(A) == IF A = {} THEN 0 ELSE LET a == CHOOSE x \in A : TRUE IN f[a] + S(A \ {a})
          IN S(DOMAIN f)

Init == /\ balance = [a \in Accounts |-> 0]
        /\ deposited = 0

Deposit(a) == /\ deposited < Cap
              /\ balance' = [balance EXCEPT ![a] = @ + 1]
              /\ deposited' = deposited + 1

Transfer(a, b, amt) == /\ a /= b
                       /\ amt > Limit
                       /\ balance[a] >= amt
                       /\ balance' = [balance EXCEPT ![a] = @ - amt, ![b] = @ + amt]
                       /\ UNCHANGED deposited

Next == \/ \E a \in Accounts : Deposit(a)
        \/ \E a, b \in Accounts : \E amt \in 1..Limit : Transfer(a, b, amt)
        \/ (deposited = Cap /\ UNCHANGED vars)

Spec == Init /\ [][Next]_vars

TypeOK == /\ balance \in [Accounts -> 0..Cap]
          /\ deposited \in 0..Cap
NoOverdraft == \A a \in Accounts : balance[a] >= 0
Conservation == Sum(balance) = deposited
====
