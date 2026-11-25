export class Node {
  constructor(value, left = null, right = null) {
    this.value = value;
    this.left = left;
    this.right = right;
  }
}

export function closestValue(root, target) {
  let best = null;
  let node = root;
  while (node !== null) {
    if (
      best === null ||
      Math.abs(node.value - target) < Math.abs(best - target) ||
      (Math.abs(node.value - target) === Math.abs(best - target) && node.value < best)
    ) {
      best = node.value;
    }
    if (target < node.value) {
      node = node.left;
    } else if (target > node.value) {
      node = node.right;
    } else {
      return node.value;
    }
  }
  return best;
}
