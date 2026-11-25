export class Node {
  constructor(value, left = null, right = null) {
    this.value = value;
    this.left = left;
    this.right = right;
  }
}

export function commonLead(root, a, b) {
  let foundA = false;
  let foundB = false;

  function walk(node) {
    if (node === null) {
      return null;
    }
    const left = walk(node.left);
    const right = walk(node.right);
    if (node.value === a) {
      foundA = true;
    }
    if (node.value === b) {
      foundB = true;
    }
    if (node.value === a || node.value === b) {
      return node;
    }
    if (left !== null && right !== null) {
      return node;
    }
    return left !== null ? left : right;
  }

  const answer = walk(root);
  if (answer === null || !foundA || !foundB) {
    return null;
  }
  return answer.value;
}
