# Hints

## 1

A breadth-first walk fits equal step costs. Here each road has its own toll.

## 2

Always extend the route with the smallest toll so far. A heap stores those routes.

## 3

When you take a town off the heap, skip the entry if a cheaper toll already settled that town. The first time you settle the goal, return that toll.
