import {render,screen} from '@testing-library/react'
import {vi,test,expect} from 'vitest'
import App from './App.jsx'

vi.stubGlobal('fetch',vi.fn(async()=>({ok:true,json:async()=>({assessments:[]})})))
test('renders loopback assessment controls and empty history',async()=>{render(<App/>);expect(screen.getByRole('heading',{name:/assessment dashboard/i})).toBeInTheDocument();expect(screen.getByLabelText(/loopback target/i)).toHaveValue('http://127.0.0.1:5055');expect(await screen.findByText(/no assessments yet/i)).toBeInTheDocument()})
