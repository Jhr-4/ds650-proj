/* eslint no-magic-numbers: 0 */
import React, { useState } from 'react';

import { CustomChartComp } from '../lib';

const sample = {
    name: 'Superstore',
    children: [
        {name: 'Furniture', children: [
            {name: 'Tables', sales: 206966, profit: -17725},
            {name: 'Chairs', sales: 328449, profit: 26590},
        ]},
        {name: 'Technology', children: [
            {name: 'Phones', sales: 330007, profit: 44516},
            {name: 'Copiers', sales: 149528, profit: 55618},
        ]},
    ],
};

const App = () => {
    const [state, setState] = useState({data: sample, selected: null});
    const setProps = (newProps) => {
        setState({...state, ...newProps});
    };

    return (
        <div>
            <CustomChartComp
                setProps={setProps}
                {...state}
            />
            <p>Selected: {String(state.selected)}</p>
        </div>
    );
};


export default App;
