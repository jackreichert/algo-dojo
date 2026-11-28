class Node {
  constructor(value) {
    this.value = value;
    this.left = null;
    this.right = null;
  }
}

export class SearchTree {
  constructor() {
    this._root = null;
    this._size = 0;
  }

  insert(value) {
    if (this._root === null) {
      this._root = new Node(value);
      this._size = 1;
      return;
    }
    let node = this._root;
    while (true) {
      if (value === node.value) {
        return;
      }
      if (value < node.value) {
        if (node.left === null) {
          node.left = new Node(value);
          this._size += 1;
          return;
        }
        node = node.left;
      } else {
        if (node.right === null) {
          node.right = new Node(value);
          this._size += 1;
          return;
        }
        node = node.right;
      }
    }
  }

  contains(value) {
    let node = this._root;
    while (node !== null) {
      if (value === node.value) {
        return true;
      }
      node = value < node.value ? node.left : node.right;
    }
    return false;
  }

  delete(value) {
    this._root = this._remove(this._root, value);
  }

  size() {
    return this._size;
  }

  inorder() {
    const values = [];
    const walk = (node) => {
      if (node === null) {
        return;
      }
      walk(node.left);
      values.push(node.value);
      walk(node.right);
    };
    walk(this._root);
    return values;
  }

  _remove(node, value) {
    if (node === null) {
      return null;
    }
    if (value < node.value) {
      node.left = this._remove(node.left, value);
      return node;
    }
    if (value > node.value) {
      node.right = this._remove(node.right, value);
      return node;
    }
    if (node.left !== null && node.right !== null) {
      let successor = node.right;
      while (successor.left !== null) {
        successor = successor.left;
      }
      node.value = successor.value;
      node.right = this._remove(node.right, successor.value);
      return node;
    }
    this._size -= 1;
    return node.left === null ? node.right : node.left;
  }
}
