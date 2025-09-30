const parser = require('@babel/parser');
const fs = require('fs');
const path = require('path');

const filePath = process.argv[2];
const fileContent = fs.readFileSync(filePath, 'utf-8');

try {
  const ast = parser.parse(fileContent, {
    sourceType: 'module',
    plugins: [
      'classProperties', 
      'objectRestSpread',
      'jsx'
    ],
  });
  console.log(JSON.stringify(ast, null, 2));
} catch (e) {
  console.error(`Erro ao analisar o código JavaScript: ${e.message}`);
  process.exit(1);
}