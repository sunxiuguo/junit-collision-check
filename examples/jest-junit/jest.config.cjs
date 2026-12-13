const mode = process.env.MODE
module.exports = {
 testEnvironment: 'node',
 testMatch: ['<rootDir>/probe.test.cjs'],
 reporters: ['default', ['jest-junit', {
  outputDirectory: '<rootDir>/reports', outputName: mode + '.xml', suiteNameTemplate: 'probe',
  classNameTemplate: 'probe',
  titleTemplate: mode === 'function' ? ({ title }) => title : '{title}',
 }]],
}
