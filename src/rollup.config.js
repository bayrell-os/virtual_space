import scss from 'rollup-plugin-scss';
import alias from '@rollup/plugin-alias';
import replace from '@rollup/plugin-replace';
import terser from '@rollup/plugin-terser';
import vue from '@vitejs/plugin-vue';
import nodeResolve from '@rollup/plugin-node-resolve';
import commonjs from '@rollup/plugin-commonjs';
import path from "path";

const isProduction = process.env.NODE_ENV === 'production';
const compress = () => isProduction ? terser() : null;

export default [
    {
		input: 'main/frontend/app.js',
		output: {
			name: 'main',
			file: 'public/dist/main.js',
			format: 'umd',
			sourcemap: true,
		},
		external: [],
		plugins: [
			alias({
				entries: [
					{
						find: "@main",
						replacement: path.resolve(__dirname, "main/frontend"),
					}
				],
			}),
			vue(),
			compress(),
			commonjs(),
			nodeResolve({ preferBuiltins: true }),
			replace({
				preventAssignment: true,
				'process.env.NODE_ENV': JSON.stringify('production'),
				'process.browser': true,
			}),
			scss({
				fileName: 'main.css',
				outputStyle: isProduction ? 'compressed' : 'expanded',
				watch: 'app/*',
				sourcemap: true,
			})
		]
	}
];