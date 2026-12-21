const path = require('path');
const webpack = require('webpack');
const WebpackDashDynamicImport = require('@plotly/webpack-dash-dynamic-import');
const packagejson = require('./package.json');

const dashLibraryName = packagejson.name.replace(/-/g, '_');

module.exports = (env, argv) => {

    let mode;

    const overrides = module.exports || {};

    // if user specified mode flag take that value
    if (argv && argv.mode) {
        mode = argv.mode;
    }

    // else if configuration object is already set (module.exports) use that value
    else if (overrides.mode) {
        mode = overrides.mode;
    }

    // else take webpack default (production)
    else {
        mode = 'production';
    }

    let filename = (overrides.output || {}).filename;
    if(!filename) {
        const modeSuffix = mode === 'development' ? 'dev' : 'min';
        filename = `${dashLibraryName}.${modeSuffix}.js`;
    }

    const entry = overrides.entry || {main: './src/lib/index.js'};

    const devtool = overrides.devtool || 'source-map';

    const externals = ('externals' in overrides) ? overrides.externals : ({
        react: 'React',
        'react-dom': 'ReactDOM',
        'plotly.js': 'Plotly',
        'prop-types': 'PropTypes',
    });

    return {
        mode,
        entry,
        output: {
            path: path.resolve(__dirname, dashLibraryName),
            chunkFilename: '[name].js',
            filename,
            library: dashLibraryName,
            libraryTarget: 'window',
        },
        devtool,
        devServer: {
            static: {
                directory: path.join(__dirname, '/')
            }
        },
        externals,
        module: {
            rules: [
                {
                    test: /\.(m?jsx?|tsx?)$/,
                    exclude: /node_modules\/(?!(loading-dev|ldrs|loadersz|spinners-react|react-loader-spinner|premium-react-loaders|react-loading-indicators|react-epic-spinners|@alerix\/m3-loading-indicator|react-spinners|gridora|thinking-orbs|@x-mesh\/ai-spinner|robot-heads|@withicons\/loaders|@yogesharc\/thinking-orbs)\/)/,
                    resolve: {
                        fullySpecified: false,
                    },
                    use: {
                        loader: 'babel-loader',
                    },
                },
                {
                    test: /\.css$/,
                    use: [
                        {
                            loader: 'style-loader',
                        },
                        {
                            loader: 'css-loader',
                        },
                    ],
                },
            ],
        },
        resolve: {
            extensions: ['.js', '.jsx', '.ts', '.tsx', '.json', '.mjs'],
            fullySpecified: false,
        },
        optimization: {
            splitChunks: {
                name: '[name].js',
                cacheGroups: {
                    async: {
                        chunks: 'async',
                        minSize: 0,
                        name(module, chunks, cacheGroupKey) {
                            return `${cacheGroupKey}-${chunks[0].name}`;
                        }
                    },
                    shared: {
                        chunks: 'all',
                        minSize: 0,
                        minChunks: 2,
                        name: 'dash_loading_components-shared'
                    }
                }
            }
        },
        plugins: [
            // @withicons/loaders loads 33 art styles through
            // import('./styles/' + name + '.js') (~27 MB). Only `line` stays
            // behind that import; the styles we offer are imported statically.
            new webpack.ContextReplacementPlugin(
                /@withicons[\\/]loaders[\\/]dist[\\/]styles$/,
                (context) => {
                    context.regExp = /^\.\/line\.js$/;
                }
            ),
            new WebpackDashDynamicImport(),
        ]
    }
};
